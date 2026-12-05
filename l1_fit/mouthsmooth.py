"""Denoise the skin around the mouth: smooth the displacement field (V - V0) so depth-sensor noise does not turn into
creases when the rig smiles / puckers. Keeps the template's own lip detail (only the displacement is smoothed).
usage: mouthsmooth.py <in.npz> <out.npz> [iters] [w_observed] [radius_mm]"""
import sys, numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, "gates"); import face_metrics as fm
src, dst = sys.argv[1], sys.argv[2]; it = int(sys.argv[3]) if len(sys.argv) > 3 else 10
wobs = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5; R = float(sys.argv[5]) if len(sys.argv) > 5 else 40.0
f = dict(np.load(src)); V, V0, bl = f["V"], f["V0"], f["lm_idx"]; F = np.load("l1_fit/base.npz")["F"]; n = len(V)
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)); A = (A + A.T).tocsr()
deg = np.asarray(A.sum(1)).ravel(); P = sp.diags(1 / np.maximum(deg, 1)) @ A
c = V0[[bl[i] for i in fm.MOUTH if bl[i] >= 0]].mean(0); d = np.linalg.norm(V0 - c, axis=1) * 1000
t = np.clip((R - d) / (0.4 * R), 0, 1); w = t * t * (3 - 2 * t)
isl = connected_components(A)[1]; w[isl != isl[bl[1]]] = 0; w[f["data"].astype(bool)] *= wobs
D = V - V0; D0 = D.copy()
for _ in range(it): D = D + w[:, None] * (P @ D - D)
f["V"] = V0 + D; np.savez(dst, **f); mv = np.linalg.norm(D - D0, axis=1) * 1000; dm = f["data"].astype(bool)
print("MOUTHSMOOTH", dict(iters=it, w_obs=wobs, n=int((w > 0).sum()), moved_p50_p90_max_mm=np.round(np.percentile(mv[w > 0], [50, 90, 100]), 2).tolist(), observed_max_mm=round(float(mv[dm].max()), 2)))
