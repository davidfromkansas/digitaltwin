"""David's brows from the capture. Step 1 measures where and how dark his brow hair is; step 2 writes it into the skin texture and builds brow strands.
 1. Per skin texel in the brow zone (within 36 mm sideways of each eye centre, 9-30 mm above it, front of the head): capture luminance in the frontal and both turned views
    (each texel weighted by how squarely the view sees it), divided by the surrounding skin's luminance (the frame closed vertically over 13 mm, so broad eye-socket shading is not counted as hair). darkness = 1 - that ratio,
    clipped at 0. The L4 lighting removal brightened the brows, so they are measured from the capture frames directly, not from the skin texture.
 2. Texture: skin under the brow darkened to (1 - TEX * darkness) (hair roots and shadow show through the hair). Strands: N per brow, rooted at texels drawn with probability
    proportional to darkness (above THR), lying LIFT degrees off the skin. Flow direction is anatomy-based, not measured (720 px video does not resolve hairs): along the brow's
    own long axis towards the temple, turned upwards near the nose end, with the upper rows angled down and the lower rows up so they meet along the middle.
Writes l5_groom/brow_dark.npy (per texel), <out skin png>, l5_groom/brows.npz (V in m world, F). usage: brows.py <skin_in.png> <skin_out.png> [N=900] [TEX=0.35] [THR=0.12] [len_mm=7] [width_mm=0.09] [LO=0.05]"""
import numpy as np, cv2, json, sys
import os; TS = {kv.split(':')[0]: float(kv.split(':')[1]) for kv in os.environ.get('BROW_TS', '').split(',') if kv}      # BROW_TS = skin-darkening factor per brow, same use as BROW_NS
import os; NS = dict(kv.split(':') for kv in os.environ.get('BROW_NS', '').split(',') if kv); NS = {k: float(v) for k, v in NS.items()}      # BROW_NS='3:0.6,4:1' = strand-count factor per brow (4 = his right, 3 = his left; checked against brow_checks.py R/L), set from brow_checks.py darkness
sys.path.insert(0, 'l4_skin'); import common as cm
a = sys.argv; N, TEX, THR, LEN, WID = [float(a[i]) if len(a) > i else d for i, d in ((3, 900), (4, 0.35), (5, 0.12), (6, 7), (7, 0.09))]; LO = float(a[8]) if len(a) > 8 else 0.05
G = cm.geo(2048); X, Nn = G['X'].astype(np.float64), G['N'].astype(np.float64); g = np.load('l4_skin/head_uv.npz', allow_pickle=True); Vh, T, M = g['V'].astype(float), g['T'], g['M']; VJ = json.load(open('l3_eyes/views.json'))
skin = (M[G['ti']] == 0); dark = np.zeros(len(X), np.float32); rng = np.random.default_rng(5); Vs, Fs = [], []; im = cv2.imread(a[1]).astype(np.float32); S = im.shape[0]; rep = {}
for m in (3, 4):
    E = Vh[np.unique(T[M == m])].mean(0); z = skin & (np.abs(X[:, 0] - E[0]) < .036) & (X[:, 2] > E[2] + .009) & (X[:, 2] < E[2] + .030) & (X[:, 1] < E[1] + .02) & (Nn[:, 1] < -0.2); zi = np.where(z)[0]; num = np.zeros(len(zi)); den = np.zeros(len(zi))
    for k, v in VJ.items():
        R, t = np.array(v['R']), np.array(v['t']); fx, fy, cx, cy = v['K']; Xc = (X[zi] - t) @ R; u, w_ = Xc[:, 0] / Xc[:, 2] * fx + cx, Xc[:, 1] / Xc[:, 2] * fy + cy; vd = (t - X[zi]); vd /= np.linalg.norm(vd, axis=1, keepdims=True); f = np.clip((Nn[zi] * vd).sum(1), 0, 1)
        Y = cv2.GaussianBlur(cv2.cvtColor(cv2.imread(f"{cm.D}/video_{int(k):06d}.jpg"), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.0); ok = (f > 0.45) & (u > 2) & (u < cm.W - 3) & (w_ > 2) & (w_ < cm.H - 3)
        if ok.sum() < 500: continue
        Y = 1 - Y / cv2.GaussianBlur(cv2.morphologyEx(Y, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (1, 41))), (0, 0), 4)      # skin level = vertical closing over 41 px (about 13 mm): fills dark bands thinner than that (the brow) but keeps the broad eye-socket shading
        y = Y[np.clip(np.round(w_).astype(int), 0, cm.H - 1), np.clip(np.round(u).astype(int), 0, cm.W - 1)]
        wt = np.where(ok, f ** 2, 0); num += wt * np.clip(y, 0, 1); den += wt
    d0 = np.where(den > 0, num / np.maximum(den, 1e-6), 0); d = np.where(d0 > THR, d0, 0)
    # keep the largest connected dark blob in UV (drops lash / lid shadow at the zone's lower edge)
    mk = np.zeros((S, S), np.uint8); mk[G['ys'][zi], G['xs'][zi]] = (d > THR) * 255; mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); nl, lab, st, _ = cv2.connectedComponentsWithStats(mk)
    if nl > 1: big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); d = np.where(lab[G['ys'][zi], G['xs'][zi]] == big, d, 0)
    # faint outer tail: texels above the lower cut-off LO that connect to the main blob, only on the temple side of the blob's centre (the nose side would add a tuft between the brows)
    xc = np.average(X[zi][d > 0, 0], weights=d[d > 0]); lo = (d0 > LO) & ((np.abs(X[zi][:, 0]) > abs(xc)) | (d > 0)); mk = np.zeros((S, S), np.uint8); mk[G['ys'][zi], G['xs'][zi]] = lo * 255; mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); nl, lab = cv2.connectedComponents(mk)
    ids = np.unique(lab[G['ys'][zi], G['xs'][zi]][d > 0]); d = np.where(lo & np.isin(lab[G['ys'][zi], G['xs'][zi]], ids[ids > 0]), d0, 0)
    dark[zi] = d * TS.get(str(m), 1.0); k = d > 0; P = X[zi][k]; w = d[k]; c = (P * w[:, None]).sum(0) / w.sum(); C = ((P - c) * w[:, None]).T @ (P - c) / w.sum(); ev, evec = np.linalg.eigh(C); ax = evec[:, -1] * np.sign(evec[0, -1] * np.sign(E[0]))      # long axis, pointing to the temple
    s_ = (P - c) @ ax; s0, s1 = np.percentile(s_, [1, 99]); up0 = np.array([0, 0, 1.0]) - ax * ax[2]; up0 /= np.linalg.norm(up0); v_ = (P - c) @ up0
    rep[m] = dict(texels=int(k.sum()), length_mm=round(float((s1 - s0) * 1000), 1), thickness_mm_p5_p95=round(float(np.subtract(*np.percentile(v_, [95, 5])) * 1000), 1), mean_dark=round(float(w.mean()), 2), max_dark=round(float(w.max()), 2), centre_above_eye_mm=round(float((c[2] - E[2]) * 1000), 1), inner_end_x_mm=round(float(P[s_ < np.percentile(s_, 2)][:, 0].mean() * 1000), 1), tilt_deg=round(float(np.degrees(np.arcsin(ax[2]))), 1))
    pw = w ** 1.5; pick = rng.choice(len(P), int(N * NS.get(str(m), 1.0)), p=pw / pw.sum()); nz = Nn[zi][k]      # roots concentrate in the band core, edges stay sparse
    for i in pick:
        n = nz[i] / np.linalg.norm(nz[i]); s = np.clip((s_[i] - s0) / (s1 - s0), 0, 1); hw = np.interp(s, [0, .3, 1], [1, 1, .5]) * rep[m]['thickness_mm_p5_p95'] / 2000; vv = np.clip(v_[i] / max(hw, 1e-4), -1, 1)
        ang = np.radians(np.interp(s, [0, 0.15, 0.4, 1], [75, 55, 18, -8]) - 22 * vv * np.clip(s / 0.3, 0, 1) + rng.normal(0, 8)); t1 = ax - n * (ax @ n); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1); t2 *= np.sign(t2[2])
        dr = np.cos(ang) * t1 + np.sin(ang) * t2; lift = np.radians(rng.uniform(8, 20)); L = LEN / 1000 * rng.uniform(0.6, 1.1) * np.interp(s, [0, .2, .8, 1], [.8, 1, 1, .7]); wv = np.cross(dr, n); b = len(Vs)
        for tt, wf in ((0, 1), (0.5, 0.8), (1, 0.15)):
            p = P[i] + n * 0.0001 + L * tt * (np.cos(lift) * dr + np.sin(lift) * n * (1 - 0.6 * tt)); Vs += [p - wv * WID / 2000 * wf, p + wv * WID / 2000 * wf]
        for j in range(2): Fs += [[b + 2 * j, b + 2 * j + 1, b + 2 * j + 3], [b + 2 * j, b + 2 * j + 3, b + 2 * j + 2]]
np.save('l5_groom/brow_dark.npy', dark); Fm = np.zeros((S, S), np.float32); Fm[G['ys'], G['xs']] = dark; Fm = cv2.GaussianBlur(Fm, (0, 0), 1.5)
cv2.imwrite(a[2], np.clip(im * (1 - TEX * Fm[..., None] * np.array([0.9, 0.95, 1.0])), 0, 255).astype(np.uint8)); np.savez('l5_groom/brows.npz', V=np.array(Vs), F=np.array(Fs)); json.dump(rep, open('l5_groom/brow_ref.json', 'w'), indent=1)
for m, r in rep.items(): print('eye', m, r)
