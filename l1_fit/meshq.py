"""B: mesh integrity of fit vs base (skin): sharp dihedral folds and edge stretch. usage: python l1_fit/meshq.py fit.npz"""
import sys, json, numpy as np
from collections import defaultdict
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; f = np.load(sys.argv[1]); V, V0 = f["V"], f["V0"]; Fs = F[FM == 0]
def fn(X):
    a = np.cross(X[Fs[:, 1]] - X[Fs[:, 0]], X[Fs[:, 2]] - X[Fs[:, 0]]); return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-15)
em = defaultdict(list)
for fi, t in enumerate(Fs):
    for a, c in ((0, 1), (1, 2), (2, 0)): em[(min(t[a], t[c]), max(t[a], t[c]))].append(fi)
P = np.array([v for v in em.values() if len(v) == 2]); E = np.array([k for k, v in em.items() if len(v) == 2])
def folds(X): n = fn(X); return (n[P[:, 0]] * n[P[:, 1]]).sum(1) < -0.2
f1, f0 = folds(V), folds(V0); r = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) / np.maximum(np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1), 1e-9)
new = f1 & ~f0; rep = dict(folds_base=int(f0.sum()), folds_fit=int(f1.sum()), new_folds=int(new.sum()), stretch_p1=round(float(np.percentile(r, 1)), 2), stretch_p99=round(float(np.percentile(r, 99)), 2))
from scipy.spatial import cKDTree
_sv = np.unique(Fs); _pr = np.array(sorted(cKDTree(V0[_sv]).query_pairs(1e-7))).reshape(-1, 2)  # skin vertices duplicated along UV seams must stay welded
_sp = np.linalg.norm(V[_sv[_pr[:, 0]]] - V[_sv[_pr[:, 1]]], axis=1) * 1000 if len(_pr) else np.zeros(1)
rep["seam_pairs"] = int(len(_pr)); rep["seam_split_max_mm"] = round(float(_sp.max()), 3); rep["seam_split_gt_0p05mm"] = int((_sp > 0.05).sum())
rep["pass"] = rep["seam_split_max_mm"] <= 0.05 and rep["new_folds"] <= 20 and rep["stretch_p1"] >= 0.5 and rep["stretch_p99"] <= 2.0
c = V[E[new]].mean(1); rep["new_fold_centroids_mm"] = (c[:: max(1, len(c) // 12)] * 1000).round(0).tolist(); print(json.dumps(rep))
