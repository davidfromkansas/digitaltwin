"""Idealized skin (David's direction change: recognisable and clean, not 1-1 realism).
python l4_skin/idealize.py <in.png> <out.png> [flatten=0.7] [detail=0.25]
Keeps features that differ strongly from the surrounding skin (lips, lid rims, nostrils); elsewhere the texture is pulled toward
one even skin tone (the median of the captured face area) and mid/fine detail (blotches, baked shadow, pores) is reduced to `detail`."""
import numpy as np, cv2, sys
sys.path.insert(0, 'l4_skin'); import common as cm
a = sys.argv; K = float(a[3]) if len(a) > 3 else 0.7; DET = float(a[4]) if len(a) > 4 else 0.25
im = cv2.imread(a[1]); S = im.shape[0]; G = cm.geo(S); Mk = np.zeros((S, S), np.float32); sk = np.load('l4_skin/head_uv.npz', allow_pickle=True)['M'][G['ti']] == 0; Mk[G['ys'][sk], G['xs'][sk]] = 1      # head skin texels only
lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
def mb(x, s): return cv2.GaussianBlur(x * Mk[..., None], (0, 0), s) / np.maximum(cv2.GaussianBlur(Mk, (0, 0), s), 1e-3)[..., None]      # blur inside the UV islands only
low, mid = mb(lab, 45), mb(lab, 5); X = G['X']; face = (X[:, 1] < np.percentile(X[:, 1], 30)) & (np.abs(X[:, 0]) < 0.05)
tone = np.median(lab[G['ys'][face], G['xs'][face]], 0); dE = np.linalg.norm(mid - low, axis=2); keep = np.clip((dE - 7) / 7, 0, 1)
yy, xx = np.mgrid[:S, :S] / S; lip = np.clip(((mid[..., 1] - tone[1]) - 0.5 * (mid[..., 2] - tone[2]) - 3) / 5, 0, 1) * ((np.abs(xx - 0.5) < 0.11) & (yy > 0.52) & (yy < 0.66))      # lips: redder than the skin tone, inside the mouth box of this UV layout
keep = cv2.GaussianBlur(np.maximum(keep, lip).astype(np.float32), (0, 0), 3)[..., None]
flat = tone + (1 - K) * (low - tone) + DET * (mid - low); out = keep * mb(lab, 1.5) + (1 - keep) * flat
out = cv2.cvtColor(out.astype(np.float32), cv2.COLOR_LAB2BGR) * 255; out = np.where(Mk[..., None] > 0, out, im); cv2.imwrite(a[2], np.clip(out, 0, 255).astype(np.uint8))
print('tone Lab', tone.round(1), 'kept feature fraction', round(float(keep[Mk > 0].mean()), 3))
