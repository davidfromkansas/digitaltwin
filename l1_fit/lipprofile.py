"""Lip sub-check: sagittal profiles (x = 0, +-10 mm) of scan vs mesh from under the nose to the chin crease; reports the
forward-profile gap in mm and plots both. usage: python l1_fit/lipprofile.py fit.npz tag"""
import sys, json, cv2, numpy as np
b = np.load("l1_fit/base.npz"); Fs = b["F"][b["FM"] == 0]; f = np.load(sys.argv[1]); V, bl = f["V"], f["lm_idx"]; Q = np.load("l1_fit/fused_cloud.npy").astype(np.float64)
sub = V[bl[2]]; zs = np.arange(sub[2] - 0.045, sub[2] + 0.002, 0.0005); img = np.full((480, 960, 3), 255, np.uint8); rep = {}
cav = np.load("l1_fit/cavity_mask.npy"); fnm = np.cross(V[Fs[:, 1]] - V[Fs[:, 0]], V[Fs[:, 2]] - V[Fs[:, 0]]); Fs = Fs[(fnm[:, 1] < -0.3 * np.linalg.norm(fnm, axis=1)) & ~cav[Fs].any(1)]  # outward-facing skin only: the slit between the lips is not scanned
P = V[Fs].reshape(-1, 3, 3); bar = np.broadcast_to(np.random.default_rng(0).dirichlet([1, 1, 1], 24), (len(Fs), 24, 3)); S = np.einsum("fkj,fjd->fkd", bar, P).reshape(-1, 3)  # dense mesh surface samples
for j, dx in enumerate((-0.010, 0.0, 0.010)):
    x = sub[0] + dx; out = []
    for pts in (Q, S):
        sl = pts[(np.abs(pts[:, 0] - x) < 0.0012) & (pts[:, 1] < sub[1] + 0.03)]; out.append(np.array([np.median(sl[np.abs(sl[:, 2] - z) < 0.0006, 1]) if (np.abs(sl[:, 2] - z) < 0.0006).sum() > 3 else np.nan for z in zs]))
    d = (out[1] - out[0]) * 1000; ok = np.isfinite(d); rep[f"x{int(dx * 1000):+d}mm"] = dict(med_abs=round(float(np.median(np.abs(d[ok]))), 2), p90_abs=round(float(np.percentile(np.abs(d[ok]), 90)), 2), max_abs=round(float(np.abs(d[ok]).max()), 2))
    for o, col in zip(out, ((0, 0, 0), (0, 0, 255))):
        pts = [(int(j * 320 + 160 + (o[k] - sub[1]) * 8000), int(470 - (zs[k] - zs[0]) * 9800)) for k in range(len(zs)) if np.isfinite(o[k])]
        cv2.polylines(img, [np.array(pts, np.int32)], False, col, 1, cv2.LINE_AA)
rep["pass"] = all(v["p90_abs"] <= 1.0 for v in rep.values()); cv2.imwrite(f"l1_fit/lipprofile_{sys.argv[2]}.jpg", img); print(json.dumps(rep))
