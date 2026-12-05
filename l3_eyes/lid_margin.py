"""Lid margins and inner corner in the skin texture. The capture cannot see the lid rims (they face the eyeball), so that skin comes from the auto-fit map, where it is bright pink.
In the capture the upper lid edge reads as a dark lash-root line, the lower rim and the inner corner as shadowed, darker skin. This darkens the skin texels by their 3D distance
to the eye-opening edge of the mesh: factor `lo` at the edge, back to 1 at `r_mm`; upper lid uses `up`. Inferred from the frontal capture frames, not measured per texel.
usage: lid_margin.py <skin_in.png> <skin_out.png> [up=0.35] [lo=0.6] [r_mm=2.5]"""
CF = 0.4   # inner-corner factor (within 6 mm of the corner and 5 mm of the lid edge)
import numpy as np, cv2, sys, collections
from scipy.spatial import cKDTree
sys.path.insert(0, 'l4_skin'); import common as cm
a = [float(x) for x in sys.argv[3:]]; up, lo, r_mm = (a + [0.35, 0.6, 2.5][len(a):]); im = cv2.imread(sys.argv[1]).astype(np.float32); S = im.shape[0]
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'].astype(float), g['T'], g['M']; G = cm.geo(S); ec = collections.Counter()
for tri in T[M == 0]:
    for i, j in ((0, 1), (1, 2), (2, 0)): ec[tuple(sorted((int(tri[i]), int(tri[j]))))] += 1
bv = np.array(sorted({v for e, c in ec.items() if c == 1 for v in e})); f = np.ones(len(G['X']), np.float32); n = 0
for m in (3, 4):
    E = V[np.unique(T[M == m])].mean(0); L = V[bv]; L = L[(np.abs(L[:, 0] - E[0]) < .022) & (np.abs(L[:, 2] - E[2]) < .014) & (L[:, 1] < -.095)]; c0, c1 = L[np.argmin(L[:, 0])], L[np.argmax(L[:, 0])]
    # densify the loop so distances are to the edge, not to its vertices
    o = np.argsort(np.arctan2(L[:, 2] - L[:, 2].mean(), L[:, 0] - L[:, 0].mean())); L = L[o]; D = np.vstack([L[i] + (L[(i + 1) % len(L)] - L[i]) * s for i in range(len(L)) for s in np.linspace(0, 1, 6)[:-1]])
    q = np.where(np.linalg.norm(G['X'] - E, axis=1) < .035)[0]; d, j = cKDTree(D).query(G['X'][q]); s = np.clip(d * 1000 / r_mm, 0, 1); s = s * s * (3 - 2 * s)
    upper = D[j, 2] > c0[2] + (c1[2] - c0[2]) * (D[j, 0] - c0[0]) / (c1[0] - c0[0]); e = np.where(upper, up, lo); f[q] = np.minimum(f[q], e + (1 - e) * s); n += int((s < 1).sum())
    ci = c0 if abs(c0[0]) < abs(c1[0]) else c1; dc = np.clip(np.linalg.norm(G['X'][q] - ci, axis=1) * 1000 / 6.0, 0, 1); dc = dc * dc * (3 - 2 * dc)   # inner corner: pink in the auto-fit map, dark in the capture
    f[q] = np.where(d * 1000 < 5, np.minimum(f[q], CF + (1 - CF) * dc), f[q])
F = np.ones((S, S), np.float32); F[G['ys'], G['xs']] = f; F = cv2.GaussianBlur(F, (0, 0), 1.0); cv2.imwrite(sys.argv[2], np.clip(im * F[..., None], 0, 255).astype(np.uint8)); print('texels darkened', n, 'min factor', round(float(F.min()), 2))
