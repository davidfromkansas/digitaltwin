"""Weld skin vertices that are duplicated along UV seams and drifted apart in the fit (the fit treats the copies as independent).
Interior islands (mouth bag halves, eye sockets, ear specks) are re-attached to the visible skin's copy, which does not move;
seams inside the main skin (scalp/neck midline) meet at their midpoint. The correction is diffused into unobserved skin only.
usage: seamweld.py <in.npz> <out.npz> [rings]"""
import sys, numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.spatial import cKDTree
src, dst = sys.argv[1:3]; RINGS = int(sys.argv[3]) if len(sys.argv) > 3 else 14
b = np.load("l1_fit/base.npz"); Fs = b["F"][b["FM"] == 0]; f = dict(np.load(src)); V, V0 = f["V"].copy(), f["V0"]; n = len(V); obs = f["data"].astype(bool)
sv = np.unique(Fs); pr = sv[np.array(sorted(cKDTree(V0[sv]).query_pairs(1e-7)))]
E = np.unique(np.sort(np.concatenate([Fs[:, [0, 1]], Fs[:, [1, 2]], Fs[:, [2, 0]]]), 1), axis=0)
A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)); A = (A + A.T).tocsr()
_, isl = connected_components(A, directed=False); main = np.bincount(isl[sv]).argmax(); ismain = isl == main
_, lab = connected_components(sp.coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (n, n)), directed=False)
C = np.zeros((n, 3)); sm = np.unique(pr); inner = []
for l in np.unique(lab[sm]):
    g = sm[lab[sm] == l]; gm = g[ismain[g]]
    if len(gm) and len(gm) < len(g): C[g] = V[gm].mean(0) - V[g]  # island copy -> visible-skin copy
    else: C[g] = V[g].mean(0) - V[g]; inner += list(g)
ring = dijkstra(A, unweighted=True, indices=np.array(inner), min_only=True) if inner else np.full(n, np.inf)
free = np.zeros(n, bool); free[sv] = True; free &= np.where(ismain, (ring < RINGS) & ~obs, True); free[sm] = False
L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; fi = np.where(free)[0]; ki = np.where(~free)[0]
C[fi] = spsolve(L[fi][:, fi].tocsc(), -(L[fi][:, ki] @ C[ki])).reshape(-1, 3)
V += C; s = np.linalg.norm(V[pr[:, 0]] - V[pr[:, 1]], axis=1) * 1000; mv = np.linalg.norm(C, axis=1) * 1000
print("SEAMWELD", dict(pairs=len(pr), split_after_max_mm=round(float(s.max()), 4), main_skin_moved_gt_0p3mm=int((ismain & (mv > 0.3)).sum()), main_skin_max_move_mm=round(float(mv[ismain].max()), 2),
      main_front_max_move_mm=round(float(mv[ismain & (V0[:, 1] < -0.03)].max()), 2), island_max_move_mm=round(float(mv[~ismain].max()), 2), observed_moved=int((obs & (mv > 0.01)).sum())))
f["V"] = V; np.savez(dst, **f)
