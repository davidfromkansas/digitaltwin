"""Even out the upper lash roots along the lid. lash_groom.py roots strands per lash card, so they sit in card-wide clumps with gaps between; on the closed eye that read as broken groups.
Per eye, upper strands are sorted along the lid and moved toward evenly spaced positions (blend EV, small jitter), sliding along a smooth curve fitted through the roots so they stay on the margin.
usage: lash_even.py [EV=0.8]   reads l5_groom/lash_groom_p53.npz, writes l5_groom/lash_groom.npz"""
import sys, numpy as np
EV = float(sys.argv[1]) if len(sys.argv) > 1 else 0.8; rng = np.random.default_rng(3)
g = np.load('l5_groom/lash_groom_p53.npz'); S = g['STR'].astype(float).copy(); R = S[:, 0]
for sg in (-1, 1):
    e = np.where(np.sign(R[:, 0]) == sg)[0]; x = R[e, 0]; cz = np.polyfit(x, R[e, 2], 2); up = e[R[e, 2] - np.polyval(cz, x) > -0.0015]
    for _ in range(2): cz = np.polyfit(R[up, 0], R[up, 2], 4); up = e[np.abs(R[e, 2] - np.polyval(cz, R[e, 0])) < 0.0012]
    x = R[up, 0]; o = np.argsort(x); up = up[o]; x = x[o]; cy = np.polyfit(x, R[up, 1], 4); cz = np.polyfit(x, R[up, 2], 4)
    q = np.linspace(x[0], x[-1], len(x)); q[1:-1] += rng.uniform(-.35, .35, len(x) - 2) * (q[1] - q[0]); xn = x + EV * (q - x)
    d = np.c_[xn - x, np.polyval(cy, xn) - np.polyval(cy, x), np.polyval(cz, xn) - np.polyval(cz, x)]; S[up] += d[:, None]
    gap = lambda v: np.percentile(np.diff(np.sort(v)) * 1000, [50, 99, 100]).round(3); print('eye', sg, 'upper', len(up), 'of', len(e), 'gap mm p50/p99/max before', gap(x), 'after', gap(xn))
np.savez('l5_groom/lash_groom.npz', STR=S.astype(np.float32), RAD=g['RAD'])
