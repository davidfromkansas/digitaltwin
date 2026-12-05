"""Brow strands as real hair curves (same render path as the head groom), derived from the brow ribbons of brows.py (l5_groom/brows.npz: 3 cross-sections per hair).
Each ribbon's centreline becomes a smooth 6-point curve; CH extra hairs per ribbon are added beside it (offset up to 0.35 mm, direction jitter 6 deg, length 0.7-1.1) so the brow reads as fine separate hairs.
Writes l5_groom/brows_groom.npz (STR m, RAD m). usage: brows_groom.py [CH=2] [radius_um=38] [min neighbours within 3 mm=25]"""
import numpy as np, sys
a = sys.argv; CH = int(a[1]) if len(a) > 1 else 1; RU = float(a[2]) if len(a) > 2 else 26; NB = int(a[3]) if len(a) > 3 else 25; NP = int(a[4]) if len(a) > 4 else 800; rng = np.random.default_rng(7)
V = np.load('l5_groom/brows.npz')['V'].reshape(-1, 3, 2, 3).mean(2)      # centreline: root, mid, tip
u = np.linspace(0, 1, 6)[None, :, None]; p0, p1, p2 = V[:, 0:1], V[:, 1:2], V[:, 2:3]
S = p0 * (1 - u) * (1 - 2 * u) + p1 * 4 * u * (1 - u) + p2 * u * (2 * u - 1)      # quadratic through the three points
from scipy.spatial import cKDTree
nn = np.array([len(x) for x in cKDTree(S[:, 0]).query_ball_point(S[:, 0], 0.003)]); S = S[nn >= NB]; u = np.linspace(0, 1, 6)[None, :, None]      # drop stray hairs away from the brow body (measurement noise at the temple)
# even the two brows (idealized likeness): each brow is its own hairs plus the other brow's hairs mirrored across the face midline (x = 0), so both get the same full shape; the capture measured a
# different partial piece on each side. Mirrored hairs are moved along the skin normal onto the nearest skin texel, since the face is not exactly symmetric. NP hairs kept per brow.
sys.path.insert(0, 'l4_skin'); import common as cm; G = cm.geo(2048); X = G['X'].astype(float); Nn = G['N'].astype(float); fz = (np.abs(X[:, 2] - S[:, 0, 2].mean()) < 0.03) & (X[:, 1] < S[:, 0, 1].max() + 0.01); Xf, Nf = X[fz], Nn[fz]; tr = cKDTree(Xf)
Sm = S * np.array([-1.0, 1, 1]); _, ix = tr.query(Sm[:, 0]); sh_ = ((Xf[ix] - Sm[:, 0]) * Nf[ix]).sum(1, keepdims=True) * Nf[ix]; Sm = Sm + sh_[:, None]; print('mirror shift mm p50/p95', np.round(np.percentile(np.linalg.norm(sh_, axis=1) * 1000, [50, 95]), 2))
S = np.concatenate([S, Sm]); x = S[:, 0, 0]; S = np.concatenate([S[m][rng.permutation(m.sum())[:NP]] for m in (x > 0, x <= 0)])
# Tail: the capture's darkness threshold dropped the faint outer tail; David's brows run past the outer eye corner and dip slightly. Hairs of the outer 30 % are copied 4 and 8 mm further out
# (dipping 15 %), then put back on the skin along its normal. An inference from his photos, not a measurement.
ax_ = np.abs(S[:, 0, 0]); T0 = S[ax_ > np.percentile(ax_, 70)]; ext = []
for dmm in (.004, .008):
    E = T0 + (np.sign(T0[:, :1, :1]) * np.array([1, 0, 0]) + np.array([0, 0, -.15])) * dmm
    for _ in range(3):
        _, ix = tr.query(E[:, 0]); E = E + (((Xf[ix] - E[:, 0]) * Nf[ix]).sum(1, keepdims=True) * Nf[ix])[:, None]
    ext.append(E)
S = np.concatenate([S] + ext)
# David's brows: fullest in the inner half, thinning to a fine tail, feathered at the nose end, skin showing between hairs. Hairs are dropped with a probability that follows that, and
# lengths are uneven (0.55-1.05) so the outline is feathered rather than a hard edge.
ax_ = np.abs(S[:, 0, 0]); lo_, hi_ = np.percentile(ax_, [1, 99]); t_ = np.clip((ax_ - lo_) / (hi_ - lo_), 0, 1)
DEN = float(a[5]) if len(a) > 5 else .6      # overall share of hairs kept: his brows are soft and sparse with skin showing through
import os; keep = DEN * np.clip(t_ / .25, .25, 1) * (1 - float(os.environ.get('BROW_TAIL', .65)) * np.clip((t_ - .5) / .5, 0, 1)); S = S[rng.uniform(0, 1, len(S)) < keep]
S = S[:, :1] + (S - S[:, :1]) * rng.uniform(.55, 1.05, (len(S), 1, 1))
out = [S]
for _ in range(CH):
    d = S[:, -1] - S[:, 0]; L = np.linalg.norm(d, axis=1, keepdims=True); j = rng.normal(0, 1, d.shape); j -= d * (j * d).sum(1, keepdims=True) / L ** 2; j /= np.linalg.norm(j, axis=1, keepdims=True)
    off = j * rng.uniform(0.00008, 0.00035, (len(S), 1)); k = rng.uniform(0.7, 1.1, (len(S), 1, 1)); bend = j * np.tan(np.radians(rng.normal(0, 6, (len(S), 1)))) * L
    out.append(S[:, :1] + off[:, None] + (S - S[:, :1]) * k + bend[:, None] * u * k)
STR = np.concatenate(out); RAD = rng.uniform(0.8, 1.2, len(STR)) * RU * 1e-6
np.savez('l5_groom/brows_groom.npz', STR=STR.astype(np.float32), RAD=RAD.astype(np.float32))
print({'brow_strands': len(STR), 'len_mm_p50': round(float(np.median(np.linalg.norm(np.diff(STR, axis=1), axis=2).sum(1)) * 1000), 1)})
