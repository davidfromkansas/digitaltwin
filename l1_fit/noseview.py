"""Shaded close-ups of the lower nose (front, from below, 3/4), base vs fit; observed verts tinted green, cavity red.
usage: python l1_fit/noseview.py fit.npz out.jpg"""
import sys, cv2, numpy as np
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; f = np.load(sys.argv[1]); V, V0, bl = f["V"], f["V0"], f["lm_idx"]; Fs = F[FM == 0]
cav = f["cav"] if "cav" in f else np.zeros(len(V0), bool); data = f["data"]
c0 = V0[bl[2]]; keep = np.linalg.norm(V0[Fs].mean(1) - c0, axis=1) < 0.035; Ft = Fs[keep]
def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) if ax == 0 else np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def view(X, R, tint):
    P = (X - X[bl[2]]) @ R.T; S = 420 / 0.07; im = np.full((420, 420, 3), 255, np.uint8)  # camera looks along +y; screen x = x, screen y = -z
    tri = P[Ft]; nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-15)
    front = nrm[:, 1] < 0; sh = np.clip(nrm @ np.array([0.3, -0.8, 0.5]), 0.05, 1)
    for i in np.argsort(-tri[:, :, 1].mean(1)):
        if not front[i]: continue
        col = np.array([200, 200, 200.0]) * sh[i]
        if tint: col = col * (np.array([0.6, 0.6, 1.0]) if cav[Ft[i]].any() else np.array([0.75, 1.0, 0.75]) if data[Ft[i]].all() else 1.0)
        cv2.fillConvexPoly(im, np.round(np.stack([210 + tri[i, :, 0] * S, 210 - tri[i, :, 2] * S], 1) * 8).astype(np.int32), col.tolist(), shift=3, lineType=cv2.LINE_AA)
    return im
rows = []
for R in (np.eye(3), rot(0, -55), rot(0, -25) @ rot(2, 40)):
    rows.append(np.hstack([view(V0, R, False), view(V, R, False), view(V, R, True)]))
cv2.imwrite(sys.argv[2], np.vstack(rows))
