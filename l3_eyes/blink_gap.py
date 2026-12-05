"""Lid gap along the tear-line mesh (it rides both lid margins). usage: blink_gap.py <neutral.npz> <posed.npz>...  -> gap in mm at inner/mid/outer thirds per eye (negative = upper lid past lower)."""
import sys, numpy as np
K = "P_eyeEdge_lod0_mesh"; N = np.load(sys.argv[1])[K].astype(float)
for f in sys.argv[1:]:
    P = np.load(f)[K].astype(float); o = []
    for sg in (1, -1):
        s = np.sign(N[:, 0]) == sg; n, p = N[s], P[s]; x = np.abs(n[:, 0]); t = (x - x.min()) / (x.max() - x.min()); g = []
        for a, b in ((0.15, 0.38), (0.38, 0.62), (0.62, 0.85)):
            q = (t >= a) & (t < b); ys = np.sort(n[q, 1]); i = np.argmax(np.diff(ys)); up = n[q, 1] > (ys[i] + ys[i + 1]) / 2; g.append(round(float(10 * (p[q][up, 1].min() - p[q][~up, 1].max())), 2))
        o.append(g)
    print(f.split("/")[-1], "L", o[0], "R", o[1])
