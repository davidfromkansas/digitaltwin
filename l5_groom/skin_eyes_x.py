"""Colour map for the Kelvin-lid copies: l5_groom/skin_groom.png with the eye surround evened out (the painted brow smudge and dark lid band no longer sit where the Kelvin lids and bound brow hairs are, and read as pale/grey patches)
and a soft dark line painted along the upper-lid crease (weights from kelvin_lids.py). The stable T_DavidSkin source is only read. usage: skin_eyes_x.py tag [strength crease] -> l5_groom/skin_groom_<tag>.png"""
import numpy as np, cv2, sys
tag = sys.argv[1]; ST, CRD = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (.8, .22)
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
im = cv2.imread('l5_groom/skin_groom.png').astype(np.float32) / 255; H, Wd = im.shape[:2]; U = np.load('l3_eyes/_uvdna.npy'); F = np.load('l3_eyes/dna_fit54t_neutral.npz')['F_head_lod0_mesh']; V = c_(np.load('l3_eyes/dna_fit54u_neutral.npz')['P_head_lod0_mesh'].astype(float)); cw = np.load(f'l3_eyes/crease_w_{tag}.npy')
wp = np.zeros(len(V))
for c in ([.0295, -.105, 1.608], [-.0314, -.1037, 1.610]): wp = np.maximum(wp, 1 - ss((np.linalg.norm(V - np.array(c), axis=1) * 1000 - 24) / 10))
px = np.c_[U[:, 0] * Wd, (1 - U[:, 1]) * H]; ok = np.ptp(U[F], axis=1).max(1) < .03
def rast(val):
    o = np.zeros((H, Wd), np.float32)
    for t in F[ok & (val[F].max(1) > 0)]: cv2.fillConvexPoly(o, np.round(px[t]).astype(np.int32), float(val[t].mean()))
    return o
mp = cv2.GaussianBlur(rast(wp), (0, 0), 6); mc = cv2.GaussianBlur(rast(cw), (0, 0), 2.5); mc /= max(mc.max(), 1e-6)
lum = im.mean(2); keep = cv2.dilate((lum < .3).astype(np.float32), np.ones((5, 5)))                    # painted lid line and caruncle stay
src = (mp < .05).astype(np.float32); ref = cv2.GaussianBlur(im * src[..., None], (0, 0), 70) / np.maximum(cv2.GaussianBlur(src, (0, 0), 70), 1e-4)[..., None]      # skin tone from outside the eye surround
low = cv2.GaussianBlur(im, (0, 0), 9); out = im + ST * (mp * (1 - keep))[..., None] * (ref - low)
out *= 1 - CRD * mc[..., None] * np.array([1., .95, .85], np.float32)                                    # BGR: crease darker and slightly warm
cv2.imwrite(f'l5_groom/skin_groom_{tag}.png', (np.clip(out, 0, 1) * 255).astype(np.uint8)); y0, y1, x0, x1 = int(H * .2), int(H * .55), int(Wd * .2), int(Wd * .8); cv2.imwrite('export/take6_groom/_t2.png', np.vstack([im[y0:y1, x0:x1], np.clip(out, 0, 1)[y0:y1, x0:x1]]) * 255)
print('surround px', int((mp > .5).sum()), 'crease px', int((mc > .5).sum()))
