"""Inner-corner skin fold (epicanthic fold), render-only edit on top of l3_eyes/V_lids.npy + lash_V.npz. In the capture the inner corner of each eye is blunt and dark: upper-lid
skin runs down over the corner and hides the pink tissue and the pointed tear-duct tip. The fit54 / no-fold lid still shows a long pale pointed inner corner.
Per eye: upper-lid skin near the inner corner (within `span` of the eye width along the eye, 0 to 10 mm above the corner-to-corner line) is moved down by up to `drop` mm and
forward by 0.4*drop so it lies in front of the lower lid and the corner; it is kept `gap` mm off the eyeball. Amount inferred by eye from the 720 px capture, not measured.
Writes l3_eyes/lash_V_epi.npz (same format as lash_V.npz). usage: epicanthus.py [drop=2.5] [span=0.3] [gap=0.5]"""
import numpy as np, sys
a = [float(x) for x in sys.argv[1:]]; drop, span, gap = a + [2.5, 0.3, 0.5][len(a):]
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T, M = g['V'].astype(float) * 1000, g['T'], g['M']; V = np.load('l3_eyes/V_lids.npy') * 1000; lv = np.load('l3_eyes/lash_V.npz')
V[lv['idx']] = lv['pos'] * 1000; V1 = V.copy(); sk = np.unique(T[M == 0]); sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
ec = {}
for tri in T[M == 0]:
    for i, j in ((0, 1), (1, 2), (2, 0)): e = (min(tri[i], tri[j]), max(tri[i], tri[j])); ec[e] = ec.get(e, 0) + 1
bv = np.array(sorted({v for e, c in ec.items() if c == 1 for v in e}))
for m in (3, 4):
    P = V0[np.unique(T[M == m])]; x = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; C = x[:3]; rad = np.sqrt(x[3] + C @ C)
    loop = bv[(np.abs(V0[bv, 0] - C[0]) < 22) & (np.abs(V0[bv, 2] - C[2]) < 14) & (V0[bv, 1] < -95)]; L = V[loop]; ci, co = (L[np.argmin(np.abs(L[:, 0]))], L[np.argmax(np.abs(L[:, 0]))])   # inner / outer corner
    w_ = abs(co[0] - ci[0]); reg = sk[(np.abs(V[sk, 0] - C[0]) < 30) & (np.abs(V[sk, 2] - C[2]) < 25) & (V[sk, 1] < -90)]; s = (V[reg, 0] - ci[0]) / (co[0] - ci[0])    # 0 at inner corner, 1 at outer
    h = V[reg, 2] - (ci[2] + (co[2] - ci[2]) * np.clip(s, 0, 1)); ws = np.where(s >= 0, 1 - sm(s / span), 1 - sm(-s / 0.12)); wh = sm((h + 0.3) / 1.5) * (1 - sm((h - 3) / 7)); w = ws * wh
    p = V[reg] + np.c_[0 * w, -0.4 * drop * w, -drop * w]; r = np.linalg.norm(p - C, axis=1); r_was = np.linalg.norm(V[reg] - C, axis=1); k = (r < np.minimum(rad + gap, r_was)) & (w > 0.02); p[k] = C + (p[k] - C) / r[k, None] * np.minimum(rad + gap, r_was)[k, None]; V[reg] = p   # never nearer the eyeball than `gap`, or than it already was (tucked rim)
    print(m, 'moved', int((w > 0.02).sum()), 'max mm', round(float(np.linalg.norm(V[reg] - V1[reg], axis=1).max()), 2), 'eye width', round(w_, 1))
idx = np.union1d(lv['idx'], np.nonzero(np.linalg.norm(V - V1, axis=1) > 1e-6)[0]); np.savez('l3_eyes/lash_V_epi.npz', idx=idx, pos=V[idx] / 1000)
