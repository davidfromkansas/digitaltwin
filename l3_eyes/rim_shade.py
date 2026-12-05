"""Lid rims and inner corner in the skin texture, by closeness to the eyeball on the EDITED lids (l3_eyes/V_lids.npy). Skin that lies against the eyeball (lid rims, the pink
inner-corner tissue) comes from the auto-fit map, bright pink; in the capture it is shadowed and dark red-brown. Texels within `g0` mm of the eyeball surface get factor `f`
(`fc` within 9 mm of the inner corner), back to 1 at `g1` mm. Inferred from the frontal capture frames.
usage: rim_shade.py <skin_in.png> <skin_out.png> [f=0.55] [fc=0.3] [g0=0.6] [g1=2.0]"""
import numpy as np, cv2, sys
sys.path.insert(0, 'l4_skin'); import common as cm
a = [float(x) for x in sys.argv[3:]]; f, fc, g0, g1 = (a + [0.55, 0.3, 0.6, 2.0][len(a):]); im = cv2.imread(sys.argv[1]).astype(np.float32); S = im.shape[0]; G = cm.geo(S)
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T, M = g['V'].astype(float) * 1000, g['T'], g['M']; Vn = np.load('l3_eyes/V_lids.npy') * 1000
Xn = G['X'].astype(float) * 1000 + (Vn - V0)[T[G['ti']]].mean(1); F = np.ones(len(Xn), np.float32); n = 0
for m in (3, 4):
    P = V0[np.unique(T[M == m])]; x = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; C = x[:3]; rad = np.sqrt(x[3] + C @ C)
    q = np.where(np.linalg.norm(Xn - C, axis=1) < rad + g1)[0]; gap = np.linalg.norm(Xn[q] - C, axis=1) - rad; s = np.clip((gap - g0) / (g1 - g0), 0, 1); s = s * s * (3 - 2 * s)
    xi = C[0] - np.sign(C[0]) * 15; w = np.clip((9 - np.abs(Xn[q, 0] - xi)) / 4, 0, 1); e = f + (fc - f) * w; F[q] = np.minimum(F[q], e + (1 - e) * s); n += int((s < 1).sum())
Fm = np.ones((S, S), np.float32); Fm[G['ys'], G['xs']] = F; Fm = cv2.GaussianBlur(Fm, (0, 0), 0.8); cv2.imwrite(sys.argv[2], np.clip(im * (1 - (1 - Fm[..., None]) * np.array([1.0, 0.95, 0.8])), 0, 255).astype(np.uint8)); print('texels darkened', n)
