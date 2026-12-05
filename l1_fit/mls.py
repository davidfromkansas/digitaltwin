"""Thin the fused depth shell to a surface: project every point onto the local plane of its neighbours (2 passes), then voxel-dedupe.
usage: python l1_fit/mls.py [radius_m]"""
import sys, numpy as np
from scipy.spatial import cKDTree
r = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0025
Q = np.load("l1_fit/fused_cloud_raw.npy").astype(np.float64)
for p, r in enumerate((0.004, 0.003, 0.0025)):
    sub = Q[np.random.default_rng(p).permutation(len(Q))[: len(Q) // 5]]; t = cKDTree(sub); K = 96
    d, nb = t.query(Q, k=K, distance_upper_bound=r, workers=-1); ok = np.isfinite(d); cnt = ok.sum(1)
    P = np.where(ok[:, :, None], sub[np.minimum(nb, len(sub) - 1)], 0.0); w = ok * np.exp(-(np.where(ok, d, 0) / (r * 0.6)) ** 2)
    c = (P * w[:, :, None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; dv = (P - c[:, None]) * np.sqrt(w)[:, :, None]
    C = np.einsum("nki,nkj->nij", dv, dv); nrm = np.linalg.eigh(C)[1][:, :, 0]
    out = Q - ((Q - c) * nrm).sum(1)[:, None] * nrm; Q = out[cnt >= 10]
    print("pass", p, "pts", len(Q), "median nbrs", int(np.median(cnt)))
key = np.unique(np.round(Q / 0.0005).astype(np.int64), axis=0, return_index=True)[1]; Q = Q[key]
np.save("l1_fit/fused_cloud.npy", Q); print("mls cloud", len(Q))
