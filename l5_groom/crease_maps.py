"""Crisp upper-lid crease for the Kelvin-lid copies as texture detail: a narrow groove line along the crease kelvin_lids.py shaped (same height above the lid margin), written into
(a) the colour map from skin_eyes_x.py (thin darker, slightly warm line) and (b) a copy of the built head's baked normal map (groove normals, Unreal/DirectX green). David's right eye is computed and
mirrored onto his left through the mirror-symmetric head UVs. Only reads the stable sources. usage: crease_maps.py tag normal_in.png [depth_mm sigma_mm dark [inner_fade h_base h_rise]] -> l5_groom/skin_groom_<tag>c.png, l5_groom/head_n_<tag>c.png"""
import numpy as np, cv2, sys
from scipy.spatial import cKDTree
from scipy.interpolate import LinearNDInterpolator
tag, NIN = sys.argv[1], sys.argv[2]; DEP, SIG, DK = (float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (.5, .35, .4); FI, HB, HR = (float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8])) if len(sys.argv) > 8 else (.12, 1., 1.5)      # inner-end fade length (share of lid width), crease height above the lid margin at the ends and extra height mid-lid, mm
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
d = np.load(f'l3_eyes/dna_{tag}_neutral.npz'); P = c_(d['P_head_lod0_mesh'].astype(float)); U = np.load('l3_eyes/_uvdna.npy'); F = np.load('l3_eyes/dna_fit54t_neutral.npz')['F_head_lod0_mesh']
E = c_(d['P_eyeEdge_lod0_mesh'].astype(float)); E = E[E[:, 0] < 0]; eD = E.mean(0) + np.array([0, .008, 0])      # about the eyeball centre: the tear-line ring centre, 8 mm back
xb = np.linspace(E[:, 0].min(), E[:, 0].max(), 15); xc = (xb[1:] + xb[:-1]) / 2; ib = np.clip(np.digitize(E[:, 0], xb) - 1, 0, 13)
top = np.array([E[ib == i][np.argmax(E[ib == i][:, 2])] if (ib == i).any() else [np.nan] * 3 for i in range(14)]); ok = ~np.isnan(top[:, 0])
zm = np.interp(P[:, 0], xc[ok], top[ok, 2]); ym = np.interp(P[:, 0], xc[ok], top[ok, 1]); sx = (P[:, 0] - xb[0]) / (xb[-1] - xb[0]); h = (P[:, 2] - zm) * 1000
near = np.where((np.linalg.norm(P - eD, axis=1) < .03) & (P[:, 1] < ym + .004))[0]
N = cv2.imread(NIN, -1); S = N.shape[0]; px = np.c_[U[:, 0] * S, (1 - U[:, 1]) * S]; x0, y0 = np.floor(px[near].min(0)).astype(int); x1, y1 = np.ceil(px[near].max(0)).astype(int); gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
f = LinearNDInterpolator(px[near], np.c_[h[near], sx[near]], fill_value=-99)(gx, gy); hh, sxx = f[..., 0], f[..., 1]
win = ss((sxx - .10) / .16) * ss((1 - sxx - .0) / FI) * (sxx > 0) * (sxx < 1); h0 = HB + HR * win; g = np.where(hh > 0, np.exp(-(hh - h0) ** 2 / (2 * SIG ** 2)) * win, 0).astype(np.float32)
wv = ss((sx - .10) / .16) * ss((1 - sx - .0) / FI) * (sx > 0) * (sx < 1); t = F[np.isin(F, near[(np.abs(h - HB - HR * wv) < 1.5)[near] & (wv > .3)[near]]).all(1)]; mmpx = np.median(np.linalg.norm(P[t[:, 0]] - P[t[:, 1]], axis=1) * 1000 / np.maximum(np.linalg.norm(px[t[:, 0]] - px[t[:, 1]], axis=1), 1e-6))
G = np.zeros((S, S), np.float32); G[y0:y1, x0:x1] = g; nl, lab, st, _ = cv2.connectedComponentsWithStats((G > .3).astype(np.uint8)); sd = np.median(px[near[(np.abs(h - HB - HR * wv) < 1.5)[near] & (wv > .3)[near]]], 0); cn = [i for i in range(1, nl) if np.hypot(*(_[i] - sd)) < .08 * S]; keep = (lab == max(cn, key=lambda i: st[i, 4])).astype(np.uint8); G *= cv2.GaussianBlur(cv2.dilate(keep, np.ones((41, 41), np.uint8)).astype(np.float32), (0, 0), 6); G = np.maximum(G, G[:, ::-1])                      # mirror onto David's left eye
Hh = -DEP * G; dx = cv2.Sobel(Hh, cv2.CV_32F, 1, 0, ksize=3) / 8 / mmpx; dy = cv2.Sobel(Hh, cv2.CV_32F, 0, 1, ksize=3) / 8 / mmpx
n = N[..., 2::-1].astype(np.float32) / 127.5 - 1; nb = n[..., :2].copy(); n[..., 0] += -dx * n[..., 2]; n[..., 1] += -dy * n[..., 2]; n /= np.linalg.norm(n, axis=2, keepdims=True)      # RGB = x, y (green down), z
np.save(f'l5_groom/crease_dn_{tag}.npy', cv2.resize(n[..., :2] - nb, (1024, 1024), interpolation=cv2.INTER_AREA))      # groove normal change, for the blink fade (crease_blink.py)
o = N.copy(); o[..., 2::-1] = np.clip((n + 1) * 127.5, 0, 255).round().astype(np.uint8); cv2.imwrite(f'l5_groom/head_n_{tag}c.png', o)
im = cv2.imread(f'l5_groom/skin_groom_{tag}.png').astype(np.float32) / 255; g2 = cv2.resize(cv2.GaussianBlur(G, (0, 0), S / im.shape[0] * .5), im.shape[1::-1], interpolation=cv2.INTER_AREA)
np.save(f'l5_groom/crease_band_{tag}.npy', g2); im *= 1 - DK * g2[..., None] * np.array([1., .95, .85], np.float32); cv2.imwrite(f'l5_groom/skin_groom_{tag}c.png', (np.clip(im, 0, 1) * 255).astype(np.uint8))
print('mm/px', round(float(mmpx), 4), 'line px', int((G > .5).sum()), 'max slope', round(float(np.hypot(dx, dy).max()), 2)); a, b = int(y0 * im.shape[0] / S) - 30, int(y1 * im.shape[0] / S) + 30
cv2.imwrite('export/take6_groom/_t6.png', np.vstack([np.clip(im, 0, 1)[a:b, int(im.shape[1] * .2):int(im.shape[1] * .8)] * 255, cv2.resize(o[..., :3], im.shape[1::-1])[a:b, int(im.shape[1] * .2):int(im.shape[1] * .8)]]))
