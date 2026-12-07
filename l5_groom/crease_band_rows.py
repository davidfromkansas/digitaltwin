"""Crease colour band along the groove row of crease_rows.py, tapered over the full lid like the fold (no build): replaces the band of crease_maps.py in the colour map and in the blink colour map.
usage: crease_band_rows.py [band_strength=.45 cm1_gain=1.0 TAG=fit54zv] -> l5_groom/skin_zg.png, l5_groom/cm1_zg.png, l5_groom/crease_band_<TAG>.npy, export/take6_groom/_band_cmp.png"""
import numpy as np, cv2, sys, os
S_, K = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (.45, 1.); TAG = sys.argv[3] if len(sys.argv) > 3 else 'fit54zv'; TP = float(os.environ.get('TAPER', .3))
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
du = np.load('l3_eyes/dna_fit54zn0_neutral.npz'); P = c_(du['P_head_lod0_mesh'].astype(float)); E = c_(du['P_eyeEdge_lod0_mesh'].astype(float)); E = E[E[:, 0] < 0]; x0, x1 = E[:, 0].min(), E[:, 0].max(); s = 1 - (P[:, 0] - x0) / (x1 - x0)
row = np.array(np.load(f'l3_eyes/crease_rows_{TAG}.npy', allow_pickle=True)[0], int); U = np.load('l3_eyes/_uvdna.npy'); old = cv2.GaussianBlur(np.load('l5_groom/crease_band_fit54z.npy'), (0, 0), 6); H, W = old.shape
px = np.c_[U[row, 0] * W, (1 - U[row, 1]) * H]; env = ss(s[row] / TP) * ss((1 - s[row]) / TP) * (s[row] > 0) * (s[row] < 1); print('row uv step px max', np.round(np.linalg.norm(np.diff(px, axis=0), axis=1).max(), 1), 'canvas', (H, W))
G = np.zeros((H, W), np.float32)
for i in range(len(row) - 1):      # each row segment in 12 pieces, so the strength runs smoothly along it
    for a in np.linspace(0, 1, 13)[:-1]:
        p, q = px[i] + (px[i + 1] - px[i]) * a, px[i] + (px[i + 1] - px[i]) * (a + 1 / 12); v = float(env[i] + (env[i + 1] - env[i]) * (a + 1 / 24)); m = np.zeros((H, W), np.uint8)
        if v > 0: cv2.line(m, tuple(np.round(p * 8).astype(int)), tuple(np.round(q * 8).astype(int)), 1, 3, cv2.LINE_8, 3); G = np.maximum(G, m * v)
right = old.copy(); right[:, W // 2:] = 0 if px[:, 0].mean() < W / 2 else right[:, W // 2:]; ys = np.where(old.max(1) > .5 * old.max())[0]; wid = lambda B: float(np.median((B > .5 * B.max(0, keepdims=True)).sum(0)[B.max(0) > .5 * B.max()]))
sg = 6.; B = cv2.GaussianBlur(G, (0, 0), sg)
for _ in range(6): sg *= wid(old) / max(wid(B), 1e-6); B = cv2.GaussianBlur(G, (0, 0), sg)      # same band width as before
B *= old.max() / B.max(); B = np.maximum(B, B[:, ::-1]); np.save(f'l5_groom/crease_band_{TAG}.npy', B); print('band width px old/new', wid(old), wid(B), 'sigma', round(sg, 2), 'peak', round(float(B.max()), 3))
x = cv2.imread('l5_groom/skin_groom_fit54x.png').astype(np.float32); r = 1 - S_ * B[..., None] * np.array([1., .95, .85], np.float32); cv2.imwrite('l5_groom/skin_zg.png', np.clip(x * r, 0, 255).astype(np.uint8))
c = cv2.imread('l5_groom/_Basecolor_Animated_CM1.png', -1).astype(np.float32); d = cv2.resize(x * (1 - r), c.shape[1::-1], interpolation=cv2.INTER_AREA); c[..., :3] += K * d; cv2.imwrite('l5_groom/cm1_zg.png', np.clip(c, 0, 255).round().astype(np.uint8))
ys, xs = np.where(np.maximum(old, B) > .05 * old.max()); a, b, l, rr = ys.min() - 20, ys.max() + 20, xs.min() - 20, xs.max() + 20; f = lambda M: (255 * M[a:b, l:rr] / old.max()).clip(0, 255).astype(np.uint8)
cv2.imwrite('export/take6_groom/_band_cmp.png', np.vstack([f(old), f(B), cv2.imread('l5_groom/skin_zf.png')[a:b, l:rr].mean(2).astype(np.uint8), cv2.imread('l5_groom/skin_zg.png')[a:b, l:rr].mean(2).astype(np.uint8)]))
