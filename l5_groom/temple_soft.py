"""Temple edge of the scalp shading in the skin texture (the near-vertical edge down each side of the forehead, which hairline_soft.py's height ramp cannot
soften): re-ramps it over SOFT mm measured as 3D distance in from the bare-skin edge, with an irregular edge and grain. Temples only (az 45-90, above the ear).
usage: temple_soft.py <skin_ref.png (before hairline_soft)> <skin_in.png> <skin_out.png> [soft_mm=14] [wobble_mm=2.5] [power=2]"""
import numpy as np, cv2, sys; sys.path.insert(0, 'l4_skin'); import common as cm; from scipy.spatial import cKDTree
a = sys.argv; SOFT = float(a[4]) if len(a) > 4 else 14; WOB = float(a[5]) if len(a) > 5 else 2.5; PW = float(a[6]) if len(a) > 6 else 2
sstep = lambda x, a_, b_: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a_) / (b_ - a_), 0, 1))
G = cm.geo(2048); X = G['X'].astype(float); ys, xs = G['ys'], G['xs']; az = np.abs(np.degrees(np.arctan2(X[:, 0], -(X[:, 1] + 0.02))))
ref = cv2.imread(a[1]).astype(np.float32); im = cv2.imread(a[2]).astype(np.float32); base = cv2.imread('l5_groom/skin_brows.png').astype(np.float32); S = im.shape[0]
w = sstep(az, 45, 58) * (1 - sstep(az, 82, 92)) * sstep(X[:, 2], 1.612, 1.630) * (X[:, 1] < 0.02)      # where this applies
dk = (base.mean(2) - ref.mean(2))[ys, xs]; bare = (dk < 12) & (az < 100) & (X[:, 2] > 1.58); cand = (w > 0) & (dk >= 12)
d = cKDTree(X[bare][::3]).query(X[cand])[0]      # distance in from the bare-skin edge
rng = np.random.default_rng(12); grain = cv2.GaussianBlur(rng.random((S, S)).astype(np.float32), (0, 0), 0.8); grain = ((grain - grain.mean()) / grain.std())[ys, xs][cand]
z = X[cand, 2]; wob = WOB / 1000 * (0.6 * np.sin(z * 420 + 0.4) + 0.4 * np.sin(z * 1130 + 1.1) + 0.15 * np.sin(z * 2300))
r = sstep(d - wob, 0.0, SOFT / 1000) ** PW; k = np.clip(r * 1.1 + 0.9 * grain * r * (1 - r), 0, 1); keep = np.ones(len(X)); keep[cand] = 1 - (1 - k) * w[cand]
K = np.ones((S, S), np.float32); K[ys, xs] = keep; K = cv2.GaussianBlur(K, (0, 0), 0.7)[..., None]
cv2.imwrite(a[3], np.clip(np.where((im.mean(2) < base.mean(2) - 4)[..., None], base + (im - base) * K, im), 0, 255).astype(np.uint8)); print('texels eased', int((keep < 0.98).sum()))
