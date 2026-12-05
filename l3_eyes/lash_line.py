"""Lash-root line in the skin texture, placed on the EDITED lids (l3_eyes/V_lids.npy). In the capture David's upper lid edge reads as one thin dark line (lash roots and their
shadow); the render shows the pale front edge of the lid instead. Skin texels of the upper lid are darkened by their distance, on the edited mesh, to the visible lid edge
(the lowest upper-lid skin outside the eyeball, per 0.5 mm step along the eye): factor `f` out to `w0` mm, back to 1 at `r` mm. Inferred from the frontal frames.
usage: lash_line.py <skin_in.png> <skin_out.png> [f=0.3] [w0=0.8] [r=2.2]"""
import numpy as np, cv2, sys
from scipy.spatial import cKDTree
sys.path.insert(0, 'l4_skin'); import common as cm
a = [float(x) for x in sys.argv[3:]]; f, w0, r = (a + [0.3, 0.8, 2.2][len(a):]); im = cv2.imread(sys.argv[1]).astype(np.float32); S = im.shape[0]; G = cm.geo(S)
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T, M = g['V'].astype(float) * 1000, g['T'], g['M']; Vn = np.load('l3_eyes/V_lids.npy') * 1000; sk = np.unique(T[M == 0])
Xn = G['X'].astype(float) * 1000 + (Vn - V0)[T[G['ti']]].mean(1); F = np.ones(len(Xn), np.float32); n = 0
for m in (3, 4):
    P = V0[np.unique(T[M == m])]; x = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; C = x[:3]; rad = np.sqrt(x[3] + C @ C)
    reg = sk[(np.abs(V0[sk, 0] - C[0]) < 20) & (V0[sk, 2] - C[2] > -1) & (V0[sk, 2] - C[2] < 14) & (V0[sk, 1] < -105) & (np.linalg.norm(Vn[sk] - C, axis=1) > rad - 0.5)]; Q = Vn[reg]; cur = []
    for x0 in np.arange(C[0] - 13, C[0] + 13, 0.5):
        b = np.abs(Q[:, 0] - x0) < 0.6
        if b.sum() and Q[b, 2].min() - C[2] < 7: cur.append(Q[b][np.argmin(Q[b, 2])])
    cur = np.array(cur); cur = np.vstack([cur[i] + (cur[i + 1] - cur[i]) * s for i in range(len(cur) - 1) for s in (0, .25, .5, .75)])
    q = np.where((np.linalg.norm(Xn - C, axis=1) < 30) & (G['X'][:, 2] * 1000 > C[2] + 1.0) & (Xn[:, 0] > cur[:, 0].min()) & (Xn[:, 0] < cur[:, 0].max()))[0]; d, _ = cKDTree(cur).query(Xn[q])
    o = np.argsort(cur[:, 0]); under = Xn[q, 2] < np.interp(Xn[q, 0], cur[o, 0], cur[o, 2]) + w0; s = np.where(under, 0, np.clip((d - w0) / (r - w0), 0, 1)); s = s * s * (3 - 2 * s)   # the edge's underside (faces the camera from below) is dark too
    end = np.clip(np.minimum(Xn[q, 0] - cur[:, 0].min(), cur[:, 0].max() - Xn[q, 0]) / 3.0, 0, 1); s = 1 - (1 - s) * end                                            # fades out over 3 mm at each corner
    F[q] = np.minimum(F[q], f + (1 - f) * s); n += int((s < 1).sum())
Fm = np.ones((S, S), np.float32); Fm[G['ys'], G['xs']] = F; Fm = cv2.GaussianBlur(Fm, (0, 0), 0.8); cv2.imwrite(sys.argv[2], np.clip(im * (1 - (1 - Fm[..., None]) * np.array([1.0, 0.95, 0.85])), 0, 255).astype(np.uint8)); print('texels darkened', n)
