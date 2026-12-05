"""Silhouette sub-problem: turn the per-row far-cheek outline offsets from l1_fit/silh.py into 3D targets for the mesh's
silhouette vertices (moved in the image plane at their own depth). Accumulates over iterations.
usage: python l1_fit/silh_targets.py fit.npz [prev_targets.npz]"""
import os, sys, json, numpy as np
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; V = np.load(sys.argv[1])["V"]; skin = np.unique(F[FM == 0]); views = json.load(open("l1_fit/all_views.json"))
T = {}
if len(sys.argv) > 2:
    p = np.load(sys.argv[2]); T = {int(i): t for i, t in zip(p["idx"], p["tgt"])}
for f in [int(x) for x in os.environ.get("SILF", "426,262").split(",")]:
    v = views[str(f)]; R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; Xc = (V[skin] - t) @ R; u = Xc[:, 0] / Xc[:, 2] * fx + cx; w = Xc[:, 1] / Xc[:, 2] * fy + cy
    rows = np.load(f"l1_fit/silh_rows_{f}.npy"); n = 0
    for y, xv, xr, side in rows:
        m = np.where(np.abs(w - y) < 1.5)[0]
        if not len(m): continue
        k = m[np.argmin(u[m])] if side < 0 else m[np.argmax(u[m])]
        if abs(u[k] - xr) > 4 or abs(xv - xr) > 20: continue
        c = Xc[k].copy(); c[0] += (xv - xr) * c[2] / fx; base = T.get(int(skin[k]), None); T[int(skin[k])] = c @ R.T + t; n += 1
    print(f, "silhouette verts", n)
idx = np.array(sorted(T)); tg = np.array([T[i] for i in idx]); print("targets", len(idx), "move mm median", (np.median(np.linalg.norm(tg - V[idx], axis=1)) * 1000).round(2))
np.savez("l1_fit/silh_targets.npz", idx=idx, tgt=tg)
