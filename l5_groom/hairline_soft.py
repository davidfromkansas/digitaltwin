"""Forehead hairline in the skin texture: the scalp darkening ended in a 2-3 mm clean arc. Re-ramps it over SOFT mm above the hairline with an irregular
(5-15 mm scale) lower edge and strand-scale grain, by blending back towards the texture without scalp darkening (skin_brows.png). Front only (az < AZ).
usage: hairline_soft.py <skin_in.png> <skin_out.png> [soft_mm=12] [wobble_mm=2.5] [az=75] [power=2.2]"""
import numpy as np, cv2, sys; sys.path.insert(0, 'l4_skin'); import common as cm
a = sys.argv; SOFT = float(a[3]) if len(a) > 3 else 12; WOB = float(a[4]) if len(a) > 4 else 2.5; AZ = float(a[5]) if len(a) > 5 else 75
src = open('l5_groom/hair.py').read().split('\n'); HL = eval(next(l for l in src if l.startswith('HL =')).split('=', 1)[1]); sstep = lambda x, a_, b_: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a_) / (b_ - a_), 0, 1))
G = cm.geo(2048); X = G['X'].astype(float); az = np.abs(np.degrees(np.arctan2(X[:, 0], -(X[:, 1] + 0.02)))); h = X[:, 2] - np.interp(az, *HL)
im = cv2.imread(a[1]).astype(np.float32); base = cv2.imread('l5_groom/skin_brows.png').astype(np.float32); S = im.shape[0]; rng = np.random.default_rng(11)
grain = cv2.GaussianBlur(rng.random((S, S)).astype(np.float32), (0, 0), 0.8); grain = ((grain - grain.mean()) / grain.std())[G['ys'], G['xs']]
x = X[:, 0]; wob = WOB / 1000 * (0.6 * np.sin(x * 420 + 0.7) + 0.4 * np.sin(x * 1130 + 2.1) + 0.15 * np.sin(x * 2300))      # irregular edge: 15, 5.5 and 2.7 mm waves
r = sstep(h - wob, 0.0, SOFT / 1000) ** float(a[6] if len(a) > 6 else 2.2); keep = np.clip(r * 1.1 + 0.45 * grain * r * (1 - r) * 4 * 0.5, 0, 1)      # share of the scalp darkening kept
keep = 1 - (1 - keep) * (1 - sstep(az, AZ - 20, AZ)) * (h < SOFT / 1000 + 0.004)
K = np.ones((S, S), np.float32); K[G['ys'], G['xs']] = keep; Mk = np.zeros((S, S), np.float32); Mk[G['ys'], G['xs']] = 1; K = np.where(Mk > 0, K, 1); K = cv2.GaussianBlur(K, (0, 0), 0.7)[..., None]
dark = (im.mean(2) < base.mean(2) - 4)[..., None]      # only where the texture is darker than bare skin (scalp shading), so brows / face are untouched
cv2.imwrite(a[2], np.clip(np.where(dark, base + (im - base) * K, im), 0, 255).astype(np.uint8)); print('texels eased', int((keep < 0.98).sum()))
