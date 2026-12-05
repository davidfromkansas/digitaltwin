"""Scalp darkening under the strand groom, drawn into the skin texture: full under the hair, graded through the fade, and at the forehead hairline a soft,
broken edge (thins over SOFT mm with strand-scale grain) instead of a painted line. Shares the hairline / fade tables with hair.py (same fields()).
usage: scalp_tex.py <skin_in.png> <skin_out.png> [dark=0.8] [soft_mm=9]"""
import numpy as np, cv2, sys, os; sys.path.insert(0, 'l4_skin'); import common as cm
sys.path.insert(0, 'l4_skin')
src = open('l5_groom/hair.py').read().split('\n'); hd = [l for l in src if l.startswith(('import', 'from'))]; i0 = next(i for i, l in enumerate(src) if l.startswith('HL =')); i1 = next(i for i, l in enumerate(src) if l.startswith('g = np.load'))
exec('\n'.join(hd + src[i0:i1]))
a = sys.argv; DARK = float(a[3]) if len(a) > 3 else 0.8; SOFT = float(a[4]) if len(a) > 4 else 9
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); M = g['M']
G = cm.geo(2048); X, Nt = G['X'].astype(float), G['N'].astype(float); sk = M[G['ti']] == 0; Lt, _, _, az = fields(X, Nt); h = X[:, 2] - np.interp(az, *HL)
rng = np.random.default_rng(5); im = cv2.imread(a[1]).astype(np.float32); S = im.shape[0]
grain = cv2.GaussianBlur(rng.random((S, S)).astype(np.float32), (0, 0), 0.7); grain = (grain - grain.mean()) / grain.std()      # strand-scale speckle
cov = np.where(sk, np.interp(Lt, [0, 2, 4, 9, 18], [0, 0.34, 0.58, 0.78, 0.92]), 0); edge = sstep(h, 0.0, SOFT / 1000); zt = X[:, 2]; ht = (az - np.interp(zt, [1.606, 1.615, 1.640, 1.675, 1.690], [73, 68, 62, 50, 45])) * 0.0016; edge = np.where((zt > 1.635) & (zt < 1.69) & (az < 84), np.minimum(edge, sstep(ht, 0.0, 0.012)), edge)      # the temple edge is near-vertical, so there it is softened across (by azimuth), not by height
gr = grain[G['ys'], G['xs']]
cov = np.clip(cov + 0.55 * sk * sstep(np.abs(X[:, 0]), 0.015, 0.035) * sstep(Lt, 3, 7) * (1 - sstep(Lt, 17, 26)), 0, 1)      # his right side: the 5-17 mm hair is brushed up off the scalp, so the skin under it is darker (else a pale streak shows between it and the stubble)
cov = cov * np.clip(edge * 1.15 + 0.35 * gr * (1 - edge), 0, 1)      # hairline: coverage ramps in with grain
cov = np.clip(cov * (1 + 0.08 * gr * (cov > 0.05)), 0, 1)      # fade: stubble grain instead of an airbrushed gradient
Fm = np.zeros((S, S), np.float32); Fm[G['ys'], G['xs']] = cov; Mk = np.zeros((S, S), np.float32); Mk[G['ys'], G['xs']] = 1; Fm = cv2.GaussianBlur(Fm, (0, 0), 1.0) / np.maximum(cv2.GaussianBlur(Mk, (0, 0), 1.0), 1e-3)
Fl = np.zeros((S, S), np.float32); Fl[G['ys'], G['xs']] = np.where(sk, sstep(Lt, 5, 15) * edge, 0); Fl = cv2.GaussianBlur(Fl, (0, 0), 1.0) / np.maximum(cv2.GaussianBlur(Mk, (0, 0), 1.0), 1e-3)      # under the full-length hair the scalp is near-black (as a hair cap would be), so a gap between strands shows dark, not skin
Fm = np.minimum(Fm + (0.95 / DARK - 1) * Fl * Fm, 0.95 / DARK)
gy = im.mean(2, keepdims=True); im = im + 0.45 * Fm[..., None] * (gy * [1.0, 0.98, 0.96] - im)      # stubble shadow is grey-black, not darkened skin tone
cv2.imwrite(a[2], np.clip(im * (1 - DARK * Fm[..., None]), 0, 255).astype(np.uint8)); print('scalp darkening mean', round(float(Fm.mean()), 3))
import subprocess; subprocess.run([sys.executable, 'l3_eyes/lid_inner.py', a[2], a[2]], check=True)      # inner eye corners: see lid_inner.py (repaints only dark texels, so repeating it is harmless)
