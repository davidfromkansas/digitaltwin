"""Nostril sub-problem: locate David's nostril openings (dark blobs under the nose) in calibrated frames, triangulate each
to 3D (mesh space), and write translation targets for the mesh's nostril rims. usage: python l1_fit/nostrils.py fit.npz [frames]"""
import sys, json, cv2, numpy as np
sys.path.insert(0, "gates"); import face_metrics as fm
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames/"
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; Fs = F[FM == 0]; f = np.load(sys.argv[1]); V, V0, bl = f["V"], f["V0"], f["lm_idx"]
views = json.load(open("l1_fit/all_views.json")); frames = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [66, 58, 74, 438, 430, 254, 262, 418, 242]
rays = {0: [], 1: []}; tiles = []
for fr in frames:
    v = views[str(fr)]; R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; im = cv2.imread(f"{D}video_{fr:06d}.jpg"); lm = fm.detect_landmarks(im)
    if lm is None: continue
    unit = np.linalg.norm(lm[33] - lm[263]); c = lm[2]; x0, x1, y0, y1 = int(c[0] - 0.42 * unit), int(c[0] + 0.42 * unit), int(c[1] - 0.22 * unit), int(c[1] + 0.12 * unit)
    roi = cv2.GaussianBlur(cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGR2LAB)[:, :, 0], (5, 5), 0).astype(float); thr = np.percentile(roi, 50) * 0.62
    n, lab, st, cen = cv2.connectedComponentsWithStats((roi < thr).astype(np.uint8)); vis = im[y0:y1, x0:x1].copy()
    for i in range(1, n):
        if st[i, 4] < 0.0015 * unit * unit or st[i, 4] > 0.03 * unit * unit: continue
        p = cen[i] + [x0, y0]; side = 0 if p[0] < c[0] else 1
        if abs(p[0] - c[0]) < 0.03 * unit: continue
        d = np.array([(p[0] - cx) / fx, (p[1] - cy) / fy, 1.0]); rays[side].append((t, R @ d / np.linalg.norm(d), fr)); cv2.circle(vis, tuple((cen[i]).astype(int)), 3, (0, 255, 0) if side else (0, 0, 255), -1)
    tiles.append(cv2.resize(vis, (320, 130)))
cv2.imwrite("l1_fit/nostril_detect.jpg", np.vstack(tiles))
c0 = np.load("l1_fit/cavity_mask.npy"); nose = V0[bl[2]]; cv = c0 & (np.linalg.norm(V0 - nose, axis=1) < 0.03)
E = np.vstack([Fs[:, [0, 1]], Fs[:, [1, 2]], Fs[:, [2, 0]]]); rimE = E[cv[E[:, 0]] ^ cv[E[:, 1]]]; rim = np.unique(rimE[~cv[rimE]]); rim = rim[V0[rim, 2] > V0[bl[1], 2] - 0.015]  # nostril rims only (the mask also holds the mouth)
# The openings face down and are not visible from the capture camera, so they are inferred: each nostril sits on the
# under-shelf of the nose, where the scan's front profile steps back from the alar surface to the upper lip.
Q = np.load("l1_fit/fused_cloud.npy").astype(np.float64); tip = V[bl[1]]; idx = []; tgt = []; rep = {}
for side in (-1, 1):
    r = rim[(V0[rim, 0] - V0[bl[1], 0]) * side > 0]; xs = V[r, 0].mean(); sl = Q[(np.abs(Q[:, 0] - xs) < 0.002) & (Q[:, 2] > tip[2] - 0.022) & (Q[:, 2] < tip[2] + 0.004)]
    zb = np.arange(tip[2] - 0.022, tip[2] + 0.004, 0.0005); yf = np.array([np.percentile(sl[np.abs(sl[:, 2] - z) < 0.0005, 1], 10) if (np.abs(sl[:, 2] - z) < 0.0005).sum() > 4 else np.nan for z in zb])
    ok = np.isfinite(yf); yf = np.interp(zb, zb[ok], yf[ok]); st = yf[:-6] - yf[6:]; k = int(np.argmax(st))  # biggest step back over 3 mm of height
    X = np.array([xs, 0.5 * (yf[k] + yf[k + 6]), zb[k + 3]]); sh = X - V[r].mean(0); idx.append(r); tgt.append(V0[r] + X - V0[r].mean(0))  # base rim translated onto the shelf
    rep[side] = dict(step_mm=round(float(st[k]) * 1000, 1), rim_verts=len(r), shelf_rel_tip_mm=((X - tip) * 1000).round(1).tolist(), rim_rel_tip_mm=((V[r].mean(0) - tip) * 1000).round(1).tolist(), shift_mm=(sh * 1000).round(1).tolist())
np.savez("l1_fit/nostril_targets.npz", idx=np.concatenate(idx), tgt=np.concatenate(tgt)); print(json.dumps(rep))
