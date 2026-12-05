"""Denoise a fit outside the likeness-critical features: smooth the displacement field (V - V0) where the phone depth is
noisy or missing (temples, hairline, chin edge, neck), leaving eyes / nose / mouth / brows untouched.
usage: smooth.py <in.npz> <out.npz> [iters] [r0_mm] [r1_mm]"""
import sys, numpy as np, scipy.sparse as sp
from scipy.spatial import cKDTree
sys.path.insert(0, "gates"); import face_metrics as fm
src, dst = sys.argv[1], sys.argv[2]; it = int(sys.argv[3]) if len(sys.argv) > 3 else 40
r0, r1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (10.0, 22.0)
f = dict(np.load(src)); V, V0, bl = f["V"], f["V0"], f["lm_idx"]; B = np.load("l1_fit/base.npz"); F = B["F"]
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); n = len(V)
A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)); A = (A + A.T).tocsr()
deg = np.asarray(A.sum(1)).ravel(); P = sp.diags(1 / np.maximum(deg, 1)) @ A
keep = [bl[i] for i in set(fm.L_EYE + fm.R_EYE + fm.MOUTH + fm.NOSE + fm.L_BROW + fm.R_BROW) if bl[i] >= 0]
d = cKDTree(V0[keep]).query(V0)[0] * 1000; t = np.clip((d - r0) / (r1 - r0), 0, 1); w = t * t * (3 - 2 * t)
w[deg == 0] = 0
from scipy.sparse.csgraph import connected_components
w[connected_components(A)[1] != connected_components(A)[1][bl[1]]] = 0  # skin shell only
if "cav" in f: w[f["cav"].astype(bool)] = 0
import os
dm = f['data'].astype(bool); eye = V0[[bl[i] for i in fm.L_EYE + fm.R_EYE if bl[i] >= 0]]; brow = V0[[bl[i] for i in fm.L_BROW + fm.R_BROW if bl[i] >= 0]]
xmid = eye[:, 0].mean(); hairy = (V0[:, 2] > brow[:, 2].max() + 0.008) | ((np.abs(V0[:, 0] - xmid) > np.abs(eye[:, 0] - xmid).max() + 0.008) & (V0[:, 2] > eye[:, 2].mean() - 0.010))
th = np.clip((d - 4.0) / 8.0, 0, 1); w[hairy] = np.maximum(w[hairy], (th * th * (3 - 2 * th))[hairy])  # hair-contaminated skin: short falloff from brows/eyes
w[dm & ~hairy] *= float(os.environ.get('DATAW', 0.03))  # measured skin: light denoise; forehead/temples (hair in the depth) and unobserved skin: full
w[connected_components(A)[1] != connected_components(A)[1][bl[1]]] = 0
if 'cav' in f: w[f['cav'].astype(bool)] = 0
D = V - V0; D0 = D.copy()
for _ in range(it): D = D + w[:, None] * (P @ D - D)
wh = np.where(hairy, w, 0.0)
for _ in range(int(os.environ.get('HAIRIT', 40))): D = D + wh[:, None] * (P @ D - D)  # extra passes on forehead/temples only
f["V"] = V0 + D; np.savez(dst, **f); mv = np.linalg.norm(D - D0, axis=1) * 1000
print("SMOOTH", dict(hairy_n=int((hairy & dm).sum()), hairy_w_med=round(float(np.median(w[hairy & dm])), 2), hairy_moved_med_p90_mm=np.round(np.percentile(mv[hairy & dm], [50, 90]), 2).tolist(), iters=it, smoothed=int((w > 0).sum()), moved_med_mm=round(float(np.median(mv[w > 0])), 3), moved_p99_mm=round(float(np.percentile(mv[w > 0], 99)), 2), moved_max_mm=round(float(mv.max()), 2), worst_at_mm=np.round(V0[mv.argmax()] * 1000).tolist()))
