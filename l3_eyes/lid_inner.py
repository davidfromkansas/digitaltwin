"""Inner eye corner (caruncle) colour: the skin tucked into the inner corner of each eye was never seen by the capture and is dark brown in the skin texture, so it shows as a grey-brown
wedge beside the eyeball. Only texels that are at the inner corner (9-19 mm from the eyeball centre towards the nose) AND darker than lid skin are repainted a moist pink; the visible lids
are left alone. Safe to run more than once. usage: lid_inner.py <skin_in.png> <skin_out.png>"""
import numpy as np, cv2, sys
sys.path.insert(0, 'l4_skin'); import common as cm
def sstep(x, a_, b_): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'], g['T'], g['M']; G = cm.geo(2048); X = G['X'].astype(float); sk = M[G['ti']] == 0
im = cv2.imread(sys.argv[1]).astype(np.float32); S = im.shape[0]; W = np.zeros((S, S), np.float32); PINK = np.array([92, 98, 160.])
lum = im.mean(2)[G['ys'], G['xs']]
for mi in (3, 4):
    c = V[np.unique(T[M == mi])].mean(0); r = X - c; d = np.linalg.norm(r, axis=1); dx = r[:, 0] * np.sign(-c[0])
    w = np.where(sk, sstep(dx, 0.008, 0.011) * (1 - sstep(d, 0.021, 0.024)) * (1 - sstep(np.abs(r[:, 2]), 0.005, 0.008)) * (1 - sstep(lum, 85, 115)), 0); W[G['ys'], G['xs']] = np.maximum(W[G['ys'], G['xs']], w)
W = cv2.GaussianBlur(W, (0, 0), 1.2)[..., None]; cv2.imwrite(sys.argv[2], np.clip(im * (1 - W) + PINK * W, 0, 255).astype(np.uint8)); print('lid-inner texels', int((W > 0.5).sum()))
