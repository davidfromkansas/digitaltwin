"""Lid rims, lash-root line and inner corner in the skin texture, by distance along the skin surface from the eye-opening edge (geo_dist.py, edited lids). Replaces lid_margin.py,
rim_shade.py and lash_line.py, whose straight-line distances also hit the lid front or missed the inner corner. That skin is not seen by the capture and comes from the auto-fit
map, pale pink; in the capture the upper lid edge is a dark lash-root line and the lower rim and inner corner are shadowed red-brown. Factors (texture multiplied, blue/green more than red):
  upper lid: `fu` out to `u0` mm, 1 at `u1` (both scaled to 35% at the corners);  lower lid: `fl` out to `l0`, 1 at `l1`;  within 7 mm of the inner corner: `fc` out to `c0`, 1 at `c1`.
Inferred from the frontal capture frames. usage: rim_geo.py <skin_in.png> <skin_out.png> [fu u0 u1 fl l0 l1 fc c0 c1]"""
import numpy as np, cv2, sys
PK = 5.0
sys.path.insert(0, 'l4_skin'); import common as cm
a = [float(x) for x in sys.argv[3:]]; fu, u0, u1, fl, l0, l1, fc, c0, c1 = a + [0.3, 6.5, 8.0, 0.45, 2.5, 4.0, 0.3, 4.0, 6.0][len(a):]; im = cv2.imread(sys.argv[1]).astype(np.float32); S = im.shape[0]; G = cm.geo(S)
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T, M = g['V'].astype(float) * 1000, g['T'], g['M']; D = np.load('l3_eyes/geo_dist.npy'); d = D[T[G['ti']]].mean(1); X = G['X'].astype(float) * 1000
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); F = np.ones(len(X), np.float32)
for m in (3, 4):
    E = V0[np.unique(T[M == m])].mean(0); q = np.where((d < 12) & (np.abs(X[:, 0] - E[0]) < 30))[0]; lp = np.where((D == 0) & (np.abs(V0[:, 0] - E[0]) < 22))[0]; L = V0[lp]; a0, a1 = L[np.argmin(L[:, 0])], L[np.argmax(L[:, 0])]
    upper = X[q, 2] > a0[2] + (a1[2] - a0[2]) * (X[q, 0] - a0[0]) / (a1[0] - a0[0]); ci = a0 if abs(a0[0]) < abs(a1[0]) else a1; wc = 1 - sm((np.abs(X[q, 0] - ci[0]) - 4) / 3)
    sx = np.clip((X[q, 0] - a0[0]) / (a1[0] - a0[0]), 0, 1); k = 0.35 + 0.65 * sm(np.minimum(sx, 1 - sx) / 0.25)        # the upper band narrows towards the corners, where the same distance reaches front skin
    e = np.where(upper, fu + (1 - fu) * sm((d[q] - u0 * k) / ((u1 - u0) * k)), fl + (1 - fl) * sm((d[q] - l0) / (l1 - l0))); ec = fc + (1 - fc) * sm((d[q] - c0) / (c1 - c0)); F[q] = np.minimum(e, 1 - wc * (1 - ec))
labt = cv2.cvtColor(im / 255, cv2.COLOR_BGR2Lab)[G['ys'], G['xs']]      # pink inner-corner tissue: texels near the inner corner redder than the lid skin around them (a* over the local median + PK)
for m in (3, 4):
    E = V0[np.unique(T[M == m])].mean(0); lp = np.where((D == 0) & (np.abs(V0[:, 0] - E[0]) < 22))[0]; L = V0[lp]; a0, a1 = L[np.argmin(L[:, 0])], L[np.argmax(L[:, 0])]; ci = a0 if abs(a0[0]) < abs(a1[0]) else a1
    q = np.where((d < 12) & (np.linalg.norm(X - ci, axis=1) < 10))[0]; ref = np.median(labt[q][d[q] > 7, 1]); pk = sm((labt[q, 1] - ref - PK) / 4); F[q] = np.minimum(F[q], 1 - pk * (1 - fc)); print('eye', m, 'pink texels', int((pk > 0.5).sum()), 'ref a*', round(float(ref), 1))
Fm = np.ones((S, S), np.float32); Fm[G['ys'], G['xs']] = F; Fm = cv2.GaussianBlur(Fm, (0, 0), 0.8); cv2.imwrite(sys.argv[2], np.clip(im * (1 - (1 - Fm[..., None]) * np.array([1.0, 0.95, 0.8])), 0, 255).astype(np.uint8)); print('texels darkened', int((F < 0.99).sum()))
