"""Re-solve unobserved cavities (mouth bag, nostril interiors) as a harmonic extension of the surrounding skin displacement,
so they follow the fitted surface without folding. usage: python l1_fit/cavity.py fit.npz"""
import os, sys, numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; p = sys.argv[1]; f = dict(np.load(p)); V, V0, data, bl = f["V"], f["V0"], f["data"], f["lm_idx"]
Fs = F[FM == 0]; n = len(V0); skin = np.zeros(n, bool); skin[np.unique(Fs)] = True
dd, _ = cKDTree(V0[data]).query(V0)
mouth = V0[bl[[13, 14]]].mean(0); nose = V0[bl[2]]
near = (np.linalg.norm(V0 - mouth, axis=1) < 0.06) | (np.linalg.norm(V0 - nose, axis=1) < 0.03)
I = skin & ~data & (dd > 0.003) & near & (V0[:, 1] > V0[bl[1], 1] + 0.004)
if "cav" in f: I |= f["cav"] & skin
E = np.unique(np.sort(np.vstack([Fs[:, [0, 1]], Fs[:, [1, 2]], Fs[:, [2, 0]]]), 1), axis=0)
A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)); A = (A + A.T).tocsr(); L = sp.diags(np.asarray(A.sum(1)).ravel()) - A
D = V - V0; ii = np.where(I)[0]; bb = np.where(~I)[0]
if os.environ.get("CAVBI", "0") == "1":  # biharmonic extension: displacement AND its gradient are continuous across the rim (no crease at the nostril edge)
    L2 = (L @ L).tocsr(); D[ii] = spsolve(L2[ii][:, ii].tocsc(), -(L2[ii][:, bb] @ D[bb]))
else: D[ii] = spsolve(L[ii][:, ii].tocsc(), -(L[ii][:, bb] @ D[bb]))
if "cav" in f and os.environ.get("WALL", "1") == "1":  # nostril walls: follow the nearest outer skin (keeps wall thickness, cavity stays inside), then lightly smooth
    cv = np.where(f["cav"] & skin)[0]; ext = np.where(skin & ~I & (dd < 0.003))[0]; d_, j = cKDTree(V0[ext]).query(V0[cv], k=16)
    w = np.exp(-(d_ / 0.003) ** 2) + 1e-9; D[cv] = (D[ext][j] * w[:, :, None]).sum(1) / w.sum(1)[:, None]
    Wn = sp.diags(1.0 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    for _ in range(8): D[cv] = 0.5 * D[cv] + 0.5 * (Wn @ D)[cv]
if os.environ.get("CAVMLS", "0") == "1":  # nostrils: carry the cavity with a smooth affine space-warp of the fitted skin around it
    sg = float(os.environ.get("CAVSIG", 0.006)); nz = ii[np.linalg.norm(V0[ii] - nose, axis=1) < 0.03]; ctl = np.where(skin & ~I & (np.linalg.norm(V0 - nose, axis=1) < 0.05))[0]; tc = cKDTree(V0[ctl])
    def warp(P):
        d_, j = tc.query(P, k=96); w = np.exp(-(d_ / sg) ** 2) + 1e-12; w /= w.sum(1, keepdims=True); p_ = V0[ctl][j]; q_ = V[ctl][j]
        pm = (w[:, :, None] * p_).sum(1); qm = (w[:, :, None] * q_).sum(1); dp = p_ - pm[:, None]; dq = q_ - qm[:, None]
        M_ = np.einsum("nk,nki,nkj->nij", w, dp, dp) + 1e-9 * np.eye(3); B_ = np.einsum("nk,nki,nkj->nij", w, dp, dq); A_ = np.linalg.solve(M_, B_)
        return np.einsum("ni,nij->nj", P - pm, A_) + qm
    rim = np.where(~I & (A @ I.astype(float) > 0))[0]; Rs = np.zeros((n, 3)); Rs[rim] = V[rim] - warp(V0[rim])  # residual at the rim, spread harmonically so the join is exact
    fx_ = np.ones(n, bool); fx_[nz] = False; fb = np.where(fx_)[0]; Rs[nz] = spsolve(L[nz][:, nz].tocsc(), -(L[nz][:, fb] @ Rs[fb]))
    D[nz] = warp(V0[nz]) + Rs[nz] - V0[nz]; print("nostril verts warped", len(nz))
f["V"] = V0 + D; np.savez(p, **f); print("cavity verts re-solved", len(ii))
