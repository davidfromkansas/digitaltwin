"""Lash-line shade in the skin colour map: a thin soft dark band along the upper lid margin where the lash roots are, as game faces paint under the lashes. The strand lashes are short
and point forward, so over the eye white they read as separate ticks; the band joins them into one line. Not eyeliner: it is WID mm wide at most and only AMT dark.
usage: lashline_shade.py [amt=0.45] [wid_mm=0.7]   reads l5_groom/skin_groom_prelash.png (made from skin_groom.png on first run), writes l5_groom/skin_groom.png"""
# tried at eye pass 75 and not used: the lid margin with the lash roots faces down under the brow fold, so the band is not visible from the front and the lash ticks over the eye white looked the same; skin_groom.png was restored from skin_groom_prelash.png
import os, sys, shutil, numpy as np, cv2
from scipy.spatial import cKDTree
AMT = float(sys.argv[1]) if len(sys.argv) > 1 else 0.45; WID = (float(sys.argv[2]) if len(sys.argv) > 2 else 0.7) / 1000
if not os.path.exists("l5_groom/skin_groom_prelash.png"): shutil.copy("l5_groom/skin_groom.png", "l5_groom/skin_groom_prelash.png")
im = cv2.imread("l5_groom/skin_groom_prelash.png").astype(np.float32); S = im.shape[0]
g = np.load("l4_skin/head_uv.npz", allow_pickle=True); V, T, UV, M = g["V"].astype(float), g["T"], g["UV"], g["M"]
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100
Pt = c_(np.load("l3_eyes/dna_fit54t_neutral.npz")["P_head_lod0_mesh"].astype(float)); Pu = c_(np.load("l3_eyes/dna_fit54u_neutral.npz")["P_head_lod0_mesh"].astype(float))
F = np.where(M == 0)[0]; hv = np.unique(T[F]); _, ix = cKDTree(Pt).query(V[hv]); X = V.copy(); X[hv] = Pu[ix]
roots = np.load("l5_groom/lash_groom.npz")["STR"][:, 0]; tr = cKDTree(roots); W = np.zeros((S, S), np.float32)
near = F[(tr.query(X[T[F]].mean(1))[0] < 0.004)]
for f in near:
    p = np.c_[UV[f][:, 0] * S, (1 - UV[f][:, 1]) * S]; x0, y0 = np.floor(p.min(0)).astype(int) - 1; x1, y1 = np.ceil(p.max(0)).astype(int) + 1
    xx, yy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); q = np.c_[xx.ravel() + .0, yy.ravel() + .0]
    A = np.c_[p[1] - p[0], p[2] - p[0]]
    if abs(np.linalg.det(A)) < 1e-9: continue
    bc = np.linalg.solve(A, (q - p[0]).T).T; b = np.c_[1 - bc.sum(1), bc]; ins = (b > -0.02).all(1)
    if not ins.any(): continue
    d = tr.query(b[ins] @ X[T[f]])[0]; w = np.clip(1 - d / WID, 0, 1); w = w * w * (3 - 2 * w)
    W[q[ins, 1].astype(int), q[ins, 0].astype(int)] = np.maximum(W[q[ins, 1].astype(int), q[ins, 0].astype(int)], w)
W = cv2.GaussianBlur(W, (0, 0), 0.8)[..., None] * AMT
cv2.imwrite("l5_groom/skin_groom.png", np.clip(im * (1 - W) + np.array([28, 30, 38], np.float32) * W, 0, 255).astype(np.uint8))
print("tris", len(near), "px shaded", int((W > 0.1).sum()), "max", float(W.max()).__round__(2))
