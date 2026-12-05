"""Robust 3D scan landmarks: MediaPipe landmarks in many near-frontal frames, lifted onto the fused cloud
(point-splat z-buffer, independent of the fitted mesh), median over frames in mesh space. -> l1_fit/lm3d.npz"""
import sys, json, cv2, numpy as np
sys.path.insert(0, "gates"); import face_metrics as fm
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"
Q = np.load("l1_fit/fused_cloud.npy").astype(np.float64); views = json.load(open("l1_fit/all_views.json")); W, H = 720, 1280
fr = sorted((abs(x["yaw"]), int(k)) for k, x in views.items()); fr = [f for a, f in fr if a < 10][:60]; out = []
for f in fr:
    v = views[str(f)]; lm = fm.detect_landmarks(cv2.imread(f"{D}/video_{f:06d}.jpg"))
    if lm is None: continue
    R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; Xc = (Q - t) @ R; z = Xc[:, 2]
    u = np.round(Xc[:, 0] / z * fx + cx).astype(int); w = np.round(Xc[:, 1] / z * fy + cy).astype(int); ok = (u >= 0) & (u < W) & (w >= 0) & (w < H) & (z > 0.05)
    Z = np.full((H, W), 9.0, np.float32); np.minimum.at(Z, (w[ok], u[ok]), z[ok].astype(np.float32)); Z = cv2.erode(Z, np.ones((5, 5), np.uint8)); Z[Z > 8] = 0
    p = lm[:478].astype(float); pi = np.clip(np.round(p).astype(int), 0, [W - 1, H - 1]); zz = Z[pi[:, 1], pi[:, 0]].astype(float)
    P = np.stack([(p[:, 0] - cx) / fx * zz, (p[:, 1] - cy) / fy * zz, zz], 1) @ R.T + t; P[zz <= 0] = np.nan; out.append(P)
out = np.array(out); med = np.nanmedian(out, 0); sp = np.nanmedian(np.linalg.norm(out - med, axis=2), 0); cnt = (~np.isnan(out[:, :, 0])).sum(0)
ok = (cnt >= len(out) * 0.7) & (sp < 0.0015); print("frames", len(out), "landmarks ok", int(ok.sum()), "/ 478; spread mm median", round(float(np.nanmedian(sp)) * 1000, 2))
for nm, (i, j) in {"eye outer-outer": (33, 263), "eye inner-inner": (133, 362), "mouth w": (61, 291), "nasion-chin": (168, 152), "nasion-subnasal": (168, 2)}.items():
    print(nm, round(float(np.linalg.norm(med[i] - med[j]) * 1000), 1), "ok", bool(ok[i] and ok[j]))
np.savez("l1_fit/lm3d.npz", P=med, ok=ok, spread=sp)
