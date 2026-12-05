"""fit54v = David's fit54u head with the stock Kelvin preset's lid shape blended in around each eye (experiment only; fit54t/fit54u are read).
Kelvin's face is rigidly aligned to David's front face, then per eye shifted so the eyeball centres coincide; the Kelvin-minus-David offset is applied with weight 1 inside R0 mm of the eye centre
falling smoothly to 0 at R1 mm. Other DNA meshes (eye shell, eye edge, lash cards, cartilage, lower LODs) follow the nearest head-lod0 vertices. usage: kelvin_lids.py [R0 R1] -> l3_eyes/dna_fit54v_neutral.npz"""
import numpy as np, sys, os
from scipy.spatial import cKDTree
R0, R1 = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (15., 30.)
SU, SL, OUT = (float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]) if len(sys.argv) > 5 else (1., 1., 'fit54v')   # vertical scale of upper/lower lid about the eye centre (narrower opening), output tag
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; ci = lambda Q: np.c_[Q[:, 0], Q[:, 2], -Q[:, 1]] * 100
h = np.load('export/mh_presets/KelvinStock_face.npz'); k = [x[:-2] for x in h.files if x.endswith('_V')][0]; W, U, UW, MW = h[k + '_V'].astype(float), h[k + '_T'], h[k + '_UV'], h[k + '_M']
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T0, M, UV0 = g['V'].astype(float), g['T'], g['M'], g['UV']
du = np.load('l3_eyes/dna_fit54u_neutral.npz'); Vt = c_(np.load('l3_eyes/dna_fit54t_neutral.npz')['P_head_lod0_mesh'].astype(float)); Vu = c_(du['P_head_lod0_mesh'].astype(float))
def key(T, UV, Mm, m):
    f = Mm == m; return {(round(u, 5), round(v, 5)): i for i, (u, v) in zip(T[f].ravel(), UV[f].reshape(-1, 2))}
a, b = key(T0, UV0, M, 0), key(U, UW, MW, 0); ks = [q for q in a if q in b]; ia = np.array([a[q] for q in ks]); ib = np.array([b[q] for q in ks]); d, j = cKDTree(Vt).query(V0[ia])
K = np.full_like(Vu, np.nan); K[j] = W[ib]; assert not np.isnan(K).any(), 'unpaired DNA verts'
face = (Vu[:, 1] < np.percentile(Vu[:, 1], 40)) & (Vu[:, 2] > np.percentile(Vu[:, 2], 35)); cb, ca = K[face].mean(0), Vu[face].mean(0); u, s, vt = np.linalg.svd((K[face] - cb).T @ (Vu[face] - ca)); Rm = vt.T @ u.T
if np.linalg.det(Rm) < 0: vt[-1] *= -1; Rm = vt.T @ u.T
tf = lambda X: (X - cb) @ Rm.T + ca; K = tf(K); D = np.zeros_like(Vu); rep = {}; EC = {}
for nm, m in (('L', 3), ('R', 4)):
    eK = tf(W[np.unique(U[MW == m])]).mean(0); eD0 = V0[np.unique(T0[M == m])].mean(0); r0 = np.linalg.norm(Vt - eD0, axis=1) < .03; eD = eD0 + (Vu[r0] - Vt[r0]).mean(0)   # David's eyeball centre (fit54t FBX), carried to fit54u by the surrounding skin
    r = np.linalg.norm(Vu - eD, axis=1) * 1000; t = np.clip((r - R0) / (R1 - R0), 0, 1); w = 1 - t * t * (3 - 2 * t); Q = K - (eK - eD); zc = eD[2] - .0005
    if os.environ.get('LIDLINE'):      # scale lid heights about the line through the two eye corners (tilted), not a level line through the eye centre: the upper lid can then arch up while the lower lid flattens toward the corner line (David: lids "should be concave up", upper arch over a nearly straight lower lid). Corners from the unscaled Kelvin-lid run (fit54v)
        Ev = c_(np.load('l3_eyes/dna_fit54v_neutral.npz')['P_eyeEdge_lod0_mesh'].astype(float)); Ev = Ev[(Ev[:, 0] > 0) == (nm == 'L')]; c0, c1 = Ev[Ev[:, 0].argmin()], Ev[Ev[:, 0].argmax()]; zc = c0[2] + (c1[2] - c0[2]) * np.clip((Q[:, 0] - c0[0]) / (c1[0] - c0[0]), -.3, 1.3)
    dz = Q[:, 2] - zc; t2 = np.clip((r - 9) / 11, 0, 1); w2 = 1 - t2 * t2 * (3 - 2 * t2); Q2 = Q.copy(); Q2[:, 2] += (np.where(dz > 0, SU, SL) - 1) * dz * w2
    rr = np.linalg.norm(Q - eD, axis=1) / np.maximum(np.linalg.norm(Q2 - eD, axis=1), 1e-9); Q2 = eD + (Q2 - eD) * (1 + (rr - 1) * w2)[:, None]; off = Q2 - Vu; D += w[:, None] * off
    EC[nm] = (eK, eD)
    rep[nm] = dict(eye_shift_mm=np.round((eK - eD) * 1000, 2).tolist(), moved_p50_max_mm=np.round(np.percentile(np.linalg.norm(w[:, None] * off, axis=1)[w > .5] * 1000, [50, 100]), 2).tolist(), n=int((w > 0).sum()))
CR, MIR = (float(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0., 0); cw = np.zeros(len(Vu)); ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
if CR > 0:      # low upper-lid crease on David's right eye: a groove CR mm deep following the lid margin (top edge of the tear-line mesh), a soft fold above it
    eK, eD = EC['R']; E = c_(du['P_eyeEdge_lod0_mesh'].astype(float)); E = E[E[:, 0] < 0]; dd, nn = cKDTree(Vu).query(E, k=4); ww = 1 / np.maximum(dd, 1e-4); ww /= ww.sum(1, keepdims=True); E = E + (D[nn] * ww[..., None]).sum(1)
    xb = np.linspace(E[:, 0].min(), E[:, 0].max(), 15); xc = (xb[1:] + xb[:-1]) / 2; ib = np.clip(np.digitize(E[:, 0], xb) - 1, 0, 13); top = np.array([E[ib == i][np.argmax(E[ib == i][:, 2])] if (ib == i).any() else [np.nan] * 3 for i in range(14)]); ok = ~np.isnan(top[:, 0]); P = Vu + D
    zm = np.interp(P[:, 0], xc[ok], top[ok, 2]); ym = np.interp(P[:, 0], xc[ok], top[ok, 1]); sx = (P[:, 0] - xb[0]) / (xb[-1] - xb[0]); win = ss((sx - .06) / .22) * ss((1 - sx - .06) / .22) * (sx > 0) * (sx < 1); h = (P[:, 2] - zm) * 1000; h0 = 1.2 + 1.8 * win
    sel = (np.linalg.norm(P - eD, axis=1) < .02) & (P[:, 1] < ym + .0006) & (h > 0); cw = np.where(sel, np.exp(-(h - h0) ** 2 / (2 * .9 ** 2)) * win, 0); fold = np.where(sel, np.exp(-(h - h0 - 2.4) ** 2 / (2 * 1.3 ** 2)) * win, 0); CRF, CRD = float(os.environ.get('CRF', .45)), float(os.environ.get('CRD', .25)); D[:, 1] += (CR * cw - CRF * CR * fold) / 1000; D[:, 2] -= CRD * CR * fold / 1000      # CRF/CRD: how far the fold above the groove comes forward / hangs down, as a share of the groove depth
    rep['crease'] = dict(n=int((cw > .3).sum()), margin_z=np.round(top[ok, 2] * 1000, 1).tolist())
if MIR:         # David's left eye region := mirror image of his right (David: "both my eyes are diff sizes -- so use my right"), about the two eyeball centres, full inside 20 mm, none beyond 34 mm
    (eKl, eDl), (eKr, eDr) = EC['L'], EC['R']; F = np.array([-1., 1, 1]); P = Vu + D; il = np.where(np.linalg.norm(Vu - eDl, axis=1) < .034)[0]; UD = np.load('l3_eyes/_uvdna.npy'); dp, pr = cKDTree(UD).query(np.c_[1 - UD[il, 0], UD[il, 1]]); assert dp.max() < 1e-4 and len(np.unique(pr)) == len(il); wm = 1 - ss((np.linalg.norm(Vu[il] - eDl, axis=1) * 1000 - 20) / 14)     # the head UV layout is mirror-symmetric: exact left/right vertex pairs
    Tg = eDl + (P[pr] - eDr) * F + np.array([0, 0, float(os.environ.get('LUP', 0)) / 1000]); mv = wm[:, None] * (Tg - P[il]); D[il] += mv; cw[il] = np.where(wm > .5, cw[pr], cw[il]); rep['mirror'] = dict(moved_p50_max_mm=np.round(np.percentile(np.linalg.norm(mv, axis=1)[wm > .5] * 1000, [50, 100]), 2).tolist())      # LUP mm: the mirrored left lid opening sits this much higher than its eyeball (David's left eyeball is about 2 mm lower than his right; the lids take up part of it, the eyeball and its joints stay)
np.save(f'l3_eyes/crease_w_{OUT}.npy', cw)
Dd = ci(D) / 1; Dd = np.c_[D[:, 0], D[:, 2], -D[:, 1]] * 100; P0 = du['P_head_lod0_mesh'].astype(float); tr = cKDTree(P0); o = {f: du[f] for f in du.files}
for f in du.files:
    if not f.startswith('P_'): continue
    P = du[f].astype(float)
    if f == 'P_head_lod0_mesh': o[f] = (P + Dd).astype(du[f].dtype); continue
    dd, nn = tr.query(P, k=4); ww = 1 / np.maximum(dd, 1e-4); ww /= ww.sum(1, keepdims=True); o[f] = (P + (Dd[nn] * ww[..., None]).sum(1)).astype(du[f].dtype)
np.savez_compressed(f'l3_eyes/dna_{OUT}_neutral.npz', **o); print(rep)
