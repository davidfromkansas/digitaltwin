"""Upper lid edge turned under (edit of l3_eyes/V_lids.npy, in place; run after make_lids.py and geo_dist.py). After the fold is removed the lid's lower rim (the strip between
the lash line and the hidden eye-opening edge) faces the camera and shows as a pale band; in the capture no rim shows, the lid front ends in a dark line on the eye.
Per eye and per position along it: the lash line is the lowest front-facing upper-lid skin within 10 mm (along the surface) of the eye-opening edge. The line is smoothed along the eye. Skin below it (and the hidden strip within 4 mm of the eye-opening edge)
is moved up behind it (`up` mm above the lash line, more the nearer they are to the eye-opening edge) and onto the eyeball (`gap` mm off it).
Lash cards stay where make_lids.py put them (at the lash line). usage: tuck_rim.py [up=0.4] [gap=0.3]"""
import numpy as np, sys, collections
from scipy.spatial import cKDTree
a = [float(x) for x in sys.argv[1:]]; up, gap = a + [0.4, 0.3][len(a):]; g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T, M = g['V'].astype(float) * 1000, g['T'], g['M']
V = np.load('l3_eyes/V_lids.npy') * 1000; V1 = V.copy(); D = np.load('l3_eyes/geo_dist.npy'); ts = T[M == 0]; sk = np.unique(ts)
fn = np.cross(V[ts[:, 1]] - V[ts[:, 0]], V[ts[:, 2]] - V[ts[:, 0]]); N = np.zeros_like(V)
for i in range(3): np.add.at(N, ts[:, i], fn)
LL = {}
for m in (3, 4):
    P = V0[np.unique(T[M == m])]; x = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; C = x[:3]; rad = np.sqrt(x[3] + C @ C)
    lp = np.where((D == 0) & (np.abs(V0[:, 0] - C[0]) < 22))[0]; a0, a1 = V0[lp][np.argmin(V0[lp, 0])], V0[lp][np.argmax(V0[lp, 0])]
    r = sk[(D[sk] < 12) & (np.abs(V0[sk, 0] - C[0]) < 22)]; s = (V0[r, 0] - a0[0]) / (a1[0] - a0[0]); r = r[(V0[r, 2] > a0[2] + (a1[2] - a0[2]) * np.clip(s, 0, 1)) & (s > 0.04) & (s < 0.96)]; s = (V0[r, 0] - a0[0]) / (a1[0] - a0[0])
    n = N[r] / np.linalg.norm(N[r], axis=1, keepdims=True); out = np.sign((n * (V[r] - C)).sum(1).mean()); front = (out * n[:, 1] < -0.5) & (D[r] > 3)      # faces the camera side (-y)
    bins = np.linspace(0.04, 0.96, 24); zc = np.array([V[r[front & (s >= b0) & (s < b1)], 2].min() if (front & (s >= b0) & (s < b1)).any() else np.nan for b0, b1 in zip(bins[:-1], bins[1:])])
    bc = (bins[:-1] + bins[1:]) / 2; ok = ~np.isnan(zc); pf = np.polyfit(bc[ok], zc[ok], 4); ze = np.polyval(pf, s); mv = (V[r, 2] < ze + 0.1) | (~front & (D[r] < 4))      # lash line smoothed along the eye (4th-order fit): a per-bin line left spikes of skin
    w = np.clip(np.minimum(s - 0.04, 0.96 - s) / 0.06, 0, 1)[mv]; i = r[mv]; tz = ze[mv] + up + 0.25 * np.clip(9 - D[i], 0, 9); p = V[i].copy(); p[:, 2] = tz; q = p - C; q[:, 1] = -np.abs(q[:, 1]); p = C + q / np.linalg.norm(q, axis=1, keepdims=True) * (rad + gap)
    LL[str(m)] = dict(a0=a0.tolist(), a1=a1.tolist(), pf=pf.tolist(), C=C.tolist(), rad=float(rad))
    V[i] += w[:, None] * (p - V[i]); print('eye', m, 'rim verts tucked', len(i), 'max move mm', round(float(np.linalg.norm(V[i] - V1[i], axis=1).max()), 2))
np.save('l3_eyes/V_lids.npy', V / 1000); import json; json.dump(LL, open('l3_eyes/lash_line.json', 'w'))      # smoothed lash line per eye, for make_lash_band.py
