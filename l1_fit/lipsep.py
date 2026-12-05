"""Separate interpenetrating lips along the (unobserved) lip slit so the rest overlap matches the stock rig (~0.4 mm).
usage: lipsep.py <in.npz> <out.npz> <rl npz with head_top_joint for lip labels>"""
import sys, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
src, dst, rl = sys.argv[1:4]; TARGET, REACH = 0.4, 5.0  # mm
f = dict(np.load(src)); m = np.load("l1_fit/_dna_map.npz"); top = np.load(rl)["head_top_joint"]
V = f["V"].copy(); idx = m["idx"]; P = V[idx] * 1000  # mm, fit axes: x, y(fwd-), z(up)
U = np.array(["LipUpper" in t for t in top]); L = np.array(["LipLower" in t for t in top])
cx = P[U | L, 0].mean(); xs = np.arange(-30, 30.5, 1.0); bu = np.full(len(xs), np.nan); tl = bu.copy()
for k, x in enumerate(xs):
    a = U & (abs(P[:, 0] - cx - x) < 1.5); b = L & (abs(P[:, 0] - cx - x) < 1.5)
    if a.any() and b.any(): bu[k], tl[k] = P[a, 2].min(), P[b, 2].max()
ok = ~np.isnan(bu); over = np.where(ok, np.maximum((tl - bu) - TARGET, 0), 0); over = gaussian_filter1d(over, 1.5)
o = np.interp(P[:, 0] - cx, xs, over, left=0, right=0); b_ = np.interp(P[:, 0] - cx, xs[ok], bu[ok]); t_ = np.interp(P[:, 0] - cx, xs[ok], tl[ok])
ss = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1))
dz = np.zeros(len(P)); dz[U] = (o / 2 * ss(1 - (P[:, 2] - b_) / REACH))[U]; dz[L] = (-o / 2 * ss(1 - (t_ - P[:, 2]) / REACH))[L]
d, j = cKDTree(V[idx]).query(V); same = d < 1e-7; V[same, 2] += dz[j[same]] / 1000
print("LIPSEP", dict(max_overlap_before_mm=round(float(np.nanmax(tl - bu)), 2), moved=int((abs(dz) > 0.05).sum()), max_move_mm=round(float(abs(dz).max()), 2), observed_moved_gt_0p3=int((f["data"].astype(bool)[idx] & (abs(dz) > 0.3)).sum())))
f["V"] = V; np.savez(dst, **f)
