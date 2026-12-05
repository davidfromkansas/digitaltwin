"""Brow area of the skin colour map, cleaned: the painted brow under the brow strands ended in hard-edged grey patches at the nose end of each brow, with pale blotches above the brow and on
the bridge (they showed as pale hard-edged patches above the eyes in every expression). Between the lids and the forehead the map is rebuilt as smooth skin plus a soft-edged
version of the darkening only: pale blotches are dropped, brow shade is kept but blurred (BLUR px) so it has no edge.
usage: brow_clean.py [blur_px=7] [keep=0.8]   reads l5_groom/skin_groom_prebrow.png (made from skin_groom.png on first run), writes l5_groom/skin_groom.png"""
import os, sys, shutil, numpy as np, cv2
BL = float(sys.argv[1]) if len(sys.argv) > 1 else 7; KEEP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8
if not os.path.exists('l5_groom/skin_groom_prebrow.png'): shutil.copy('l5_groom/skin_groom.png', 'l5_groom/skin_groom_prebrow.png')
im = cv2.imread('l5_groom/skin_groom_prebrow.png').astype(np.float32); S = im.shape[0]
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, UV, M = g['V'].astype(float), g['T'], g['UV'], g['M']
zl = float(np.load('l5_groom/lash_groom.npz')['STR'][:, 0, 2].mean()); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
w = ss(V[:, 2], zl + 0.007, zl + 0.012) * (1 - ss(V[:, 2], zl + 0.034, zl + 0.042)) * (1 - ss(np.abs(V[:, 0]), 0.060, 0.070)) * (V[:, 1] < -0.05)      # band from just above the upper lids to the low forehead, front of the face
w = np.maximum(w, (1 - ss(np.abs(V[:, 0]), 0.008, 0.014)) * ss(V[:, 2], zl - 0.012, zl - 0.006) * (1 - ss(V[:, 2], zl + 0.034, zl + 0.042)) * (V[:, 1] < -0.05))      # and the bridge of the nose between the eyes (pale dot)
W = np.zeros((S, S), np.float32)
for f in np.where((M == 0) & (w[T].max(1) > 0.01))[0]:
    cv2.fillConvexPoly(W, np.round(np.c_[UV[f][:, 0] * S, (1 - UV[f][:, 1]) * S]).astype(np.int32), float(w[T[f]].mean()))
W = cv2.GaussianBlur(W, (0, 0), 6)[..., None]
med = np.dstack([cv2.medianBlur(im[..., c].astype(np.uint8), 61) for c in range(3)]).astype(np.float32); low = cv2.GaussianBlur(med, (0, 0), 14)      # skin without brow or blotches
dk = np.minimum((im - low).mean(2), 0); dk = cv2.GaussianBlur(dk, (0, 0), BL) * KEEP      # darkening only, soft
new = low * (1 + dk / np.maximum(low.mean(2), 1))[..., None]
cv2.imwrite('l5_groom/skin_groom.png', np.clip(im * (1 - W) + new * W, 0, 255).astype(np.uint8)); print('px', int((W > 0.5).sum()))
