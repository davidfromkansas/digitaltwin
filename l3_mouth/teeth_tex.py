"""Teeth / gums / tongue / mouth-lining colour texture for the head's own teeth mesh (material slot 1), painted from the mesh geometry: no MetaHuman teeth texture is reused.
Each arch is one connected piece holding teeth and gum; the crown is the ~8 mm nearest the local biting edge, the rest is gum. Colour darkens towards the throat (baked occlusion).
usage: teeth_tex.py [out=l3_mouth/David_Teeth.png] [size=1024]"""
import numpy as np, cv2, sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
a = sys.argv; OUT = a[1] if len(a) > 1 else 'l3_mouth/David_Teeth.png'; S = int(a[2]) if len(a) > 2 else 1024
def sstep(x, a_, b_): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, UV, M = g['V'], g['T'], g['UV'], g['M']; Tt = T[M == 1]; uv = UV[M == 1]
_, inv = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_inverse=True); W = inv[Tt]; n = inv.max() + 1
nc, lab = connected_components(coo_matrix((np.ones(len(W) * 3), (np.r_[W[:, 0], W[:, 1], W[:, 2]], np.r_[W[:, 1], W[:, 2], W[:, 0]])), shape=(n, n)), directed=False); tl = lab[W[:, 0]]
ENAMEL, GUM, TONGUE, LINING = np.array([196, 214, 226.]), np.array([92, 88, 176.]), np.array([98, 92, 178.]), np.array([70, 62, 138.])      # BGR
arch = []; col = np.zeros((len(Tt), 3, 3)); ids, cnt = np.unique(tl, return_counts=True); big = ids[np.argsort(-cnt)]; rep = {}
for i in ids:
    m = tl == i; P = V[Tt[m]]; z = P[..., 2]; zc = P[..., 2].mean()
    if i in big[:2]:      # the two arches
        up = zc == max(V[Tt[tl == j]][..., 2].mean() for j in big[:2]); az = np.arctan2(P[..., 0], -(P[..., 1] + 0.075)); bins = np.linspace(-np.pi, np.pi, 73); bi = np.clip(np.digitize(az, bins) - 1, 0, 71)
        ext = np.array([(z[bi == b].min() if up else z[bi == b].max()) if (bi == b).any() else np.nan for b in range(72)]); okb = ~np.isnan(ext); ext = np.interp(np.arange(72), np.nonzero(okb)[0], ext[okb]); ext = np.convolve(np.r_[ext[-2:], ext, ext[:2]], np.ones(5) / 5, 'valid')
        d = np.abs(z - ext[bi]); crown = 0.0085 - 0.0022 * sstep(np.abs(az), 0.7, 1.4)      # crown height from the local biting edge (the arch is not flat, so one bite plane mislabels the front teeth); molars are shorter
        w = sstep(d, crown - 0.0008, crown + 0.0008)[..., None]; c = ENAMEL * (1 - 0.10 * sstep(d, 0.002, crown)[..., None]) * (1 - w) + GUM * w; rep['upper' if up else 'lower'] = [int(m.sum()), round(float(w.mean()), 2)]
    elif cnt[ids == i][0] > 800: c = np.broadcast_to(TONGUE, P.shape).copy(); rep['tongue'] = int(m.sum())
    else: c = np.broadcast_to(LINING, P.shape).copy()
    occ = 1 - 0.5 * sstep(P[..., 1], -0.112, -0.065)[..., None]; col[m] = c * occ      # darker towards the throat
im = np.zeros((S * 4, S * 4, 3), np.float32); im[:] = LINING * 0.6; idm = np.full((S * 4, S * 4), -1, np.int32)
for t in np.argsort([-cnt[ids == l][0] for l in tl], kind='stable')[::-1]:      # small pieces first, arches last
    p = np.stack([uv[t, :, 0] * S * 4, (1 - uv[t, :, 1]) * S * 4], 1); x0, y0 = np.floor(p.min(0)).astype(int) - 1; x1, y1 = np.ceil(p.max(0)).astype(int) + 2; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S * 4), min(y1, S * 4)
    if x1 <= x0 or y1 <= y0: continue
    yy, xx = np.mgrid[y0:y1, x0:x1]; q = np.stack([xx + 0.5, yy + 0.5], -1) - p[0]; e1, e2 = p[1] - p[0], p[2] - p[0]; dd = e1[0] * e2[1] - e1[1] * e2[0]
    if abs(dd) < 1e-9: continue
    b1 = (q[..., 0] * e2[1] - q[..., 1] * e2[0]) / dd; b2 = (e1[0] * q[..., 1] - e1[1] * q[..., 0]) / dd; b0 = 1 - b1 - b2; ok = (b0 >= -0.02) & (b1 >= -0.02) & (b2 >= -0.02)
    idm[y0:y1, x0:x1][ok] = tl[t]; im[y0:y1, x0:x1][ok] = (b0[..., None] * col[t, 0] + b1[..., None] * col[t, 1] + b2[..., None] * col[t, 2])[ok]
im = cv2.resize(im, (S, S), interpolation=cv2.INTER_AREA); cv2.imwrite(OUT, np.clip(im, 0, 255).astype(np.uint8)); print(rep, OUT)
