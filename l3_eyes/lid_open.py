"""Lid-margin loop per eye on a head-lod0 neutral (npz P_head_lod0_mesh): opening height/width, margin centre vs eyeball centre. usage: lid_open.py tag [tag...]"""
import numpy as np, sys
from scipy.spatial import cKDTree
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T0, M = g['V'].astype(float), g['T'], g['M']
Vt = c_(np.load('l3_eyes/dna_fit54t_neutral.npz')['P_head_lod0_mesh'].astype(float)); tr = cKDTree(Vt)
T = T0[M == 0]; _, w = np.unique(np.round(V0, 6), axis=0, return_inverse=True); Tw = w[T]; e = np.sort(np.r_[Tw[:, [0, 1]], Tw[:, [1, 2]], Tw[:, [2, 0]]], 1); ue, n = np.unique(e, axis=0, return_counts=True); bv = np.unique(ue[n == 1]); first = {}
for i, x in enumerate(w): first.setdefault(x, i)
bi = np.array([first[x] for x in bv]); loops = {}
for nm, m in (('L', 3), ('R', 4)):
    ec = V0[np.unique(T0[M == m])].mean(0); s = bi[np.linalg.norm(V0[bi] - ec, axis=1) < .022]; loops[nm] = (tr.query(V0[s])[1], ec)
if __name__ == '__main__':
    for tag in sys.argv[1:]:
        V = c_(np.load(f'l3_eyes/dna_{tag}_neutral.npz')['P_head_lod0_mesh'].astype(float)); o = {}
        for nm, (ix, ec) in loops.items():
            P = V[ix] * 1000; x = P[:, 0]; xm = (x.min() + x.max()) / 2; mid = np.abs(x - xm) < 3; o[nm] = dict(n=len(ix), width=round(np.ptp(x), 1), height=round(np.ptp(P[mid, 2]), 1), top=round(P[mid, 2].max(), 1), bot=round(P[mid, 2].min(), 1), xmid=round(xm, 1), eyez=round(ec[2] * 1000, 1), eyex=round(ec[0] * 1000, 1))
        print(tag, o)
