"""Corrected upper-lid fold, input shape only (no build): from the no-crease Kelvin-lid shape (fit54zn0) move two whole mesh rows of David's right upper lid -- one edge loop back (groove), the loop above it forward and down (fold) --
with one depth along the lid that tapers smoothly to zero at both eye corners; mirrored to the left lid by the exact UV vertex pairs. The raised left eyeball meshes that only fit54zb holds are carried over from it.
env GROOVE/FWD/DOWN mm (0.9/1.0/0.6), GD0 mm distance along the skin from the lid edge to the groove row at mid-lid (10.9: first row of the outer hood skin above the hood's lower edge), TAPER share of the lid over which each end fades (0.3). usage: crease_rows.py [OUT=fit54zv] -> l3_eyes/dna_<OUT>_neutral.npz, prints the depth profile"""
import numpy as np, sys, os
from scipy.spatial import cKDTree
from collections import defaultdict
OUT = sys.argv[1] if len(sys.argv) > 1 else 'fit54zv'; GR, FW, DN, GD0, TP = (float(os.environ.get(k, v)) for k, v in (('GROOVE', .9), ('FWD', 1.), ('DOWN', .6), ('GD0', 10.9), ('TAPER', .3)))
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T0, M = g['V'].astype(float), g['T'], g['M']; du = np.load('l3_eyes/dna_fit54zn0_neutral.npz'); P = c_(du['P_head_lod0_mesh'].astype(float))
d, j = cKDTree(c_(np.load('l3_eyes/dna_fit54t_neutral.npz')['P_head_lod0_mesh'].astype(float))).query(V0); T = j[T0[M == 0]]; adj = defaultdict(set)
for t in T:
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): adj[a].add(b); adj[b].add(a)
E = c_(du['P_eyeEdge_lod0_mesh'].astype(float)); E = E[E[:, 0] < 0]; x0, x1 = E[:, 0].min(), E[:, 0].max(); S = lambda x: 1 - (x - x0) / (x1 - x0)      # 0 inner corner .. 1 outer corner
xb = np.linspace(x0, x1, 29); ib = np.clip(np.digitize(E[:, 0], xb) - 1, 0, 27); top = np.array([E[ib == i][np.argmax(E[ib == i][:, 2])] for i in range(28) if (ib == i).any()]); st = S(top[:, 0]); k = (st > .05) & (st < .95)
cz, cy = np.polyfit(st[k], top[k, 2], 4), np.polyfit(st[k], top[k, 1], 4); rz = np.abs(np.polyval(cz, st[k]) - top[k, 2]).max() * 1000      # smooth lid-edge curve (height and depth against position along the lid)
s = S(P[:, 0]); h = (P[:, 2] - np.polyval(cz, np.clip(s, .05, .95))) * 1000; fr = (P[:, 1] - np.polyval(cy, np.clip(s, .05, .95))) * 1000
def walk(v0, sgn):      # follow the edge loop from v0 along the lid (sgn = direction in x), always taking the neighbour most in line with the last step
    row, dr = [v0], np.array([sgn, 0., 0.])
    while True:
        v = row[-1]; c = [(float((P[u] - P[v]) @ dr / np.linalg.norm(P[u] - P[v])), u) for u in adj[v] if u not in row]; c = [q for q in c if q[0] > .55]
        if not c: break
        cs, u = max(c); n = (P[u] - P[v]) / np.linalg.norm(P[u] - P[v]); dr = n; row.append(u)
        if not -.12 < s[u] < 1.12 or len(row) > 60: break
    return row
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
ed = np.array([(a_, b_) for a_ in adj for b_ in adj[a_]]); Wg = coo_matrix((np.linalg.norm(P[ed[:, 0]] - P[ed[:, 1]], axis=1), (ed[:, 0], ed[:, 1])), shape=(len(P), len(P))).tocsr(); gd = dijkstra(Wg, indices=np.unique(cKDTree(P).query(top)[1]), min_only=True) * 1000      # distance along the skin from the lid edge: tells the outer hood skin from the layer tucked under it
cand = np.where((np.abs(s - .5) < .03) & (P[:, 0] < 0) & (np.abs(gd - GD0) < 1.2))[0]; a0 = cand[np.abs(gd[cand] - GD0).argmin()]
up = [u for u in adj[a0] if gd[u] > gd[a0] + .8 and abs(s[u] - s[a0]) < .03]; b0 = min(up, key=lambda u: np.linalg.norm(P[u] - P[a0]))
rows = [walk(v, 1)[::-1][:-1] + walk(v, -1) for v in (a0, b0)]; assert not set(rows[0]) & set(rows[1]), 'rows cross'
env = lambda q: ss(q / TP) * ss((1 - q) / TP) * (q > 0) * (q < 1); D = np.zeros_like(P)
D[rows[0], 1] += GR * env(s[rows[0]]) / 1000; D[rows[1], 1] -= FW * env(s[rows[1]]) / 1000; D[rows[1], 2] -= DN * env(s[rows[1]]) / 1000
UD = np.load('l3_eyes/_uvdna.npy'); mv = np.where(np.abs(D).sum(1) > 0)[0]; dp, pr = cKDTree(UD).query(np.c_[1 - UD[mv, 0], UD[mv, 1]]); assert dp.max() < 1e-4; D[pr] = D[mv] * np.array([-1., 1, 1])      # left lid: mirror pairs
Dd = np.c_[D[:, 0], D[:, 2], -D[:, 1]] * 100; P0 = du['P_head_lod0_mesh'].astype(float); tr = cKDTree(P0); o = {f: du[f] for f in du.files}; zb = np.load('l3_eyes/dna_fit54zb_neutral.npz'); carried = [f for f in zb.files if f not in du.files]; o.update({f: zb[f] for f in carried})
for f in du.files:
    if not f.startswith('P_'): continue
    if f == 'P_head_lod0_mesh': o[f] = (P0 + Dd).astype(du[f].dtype); continue
    Q = du[f].astype(float); dd, nn = tr.query(Q, k=4); ww = 1 / np.maximum(dd, 1e-4); ww /= ww.sum(1, keepdims=True); o[f] = (Q + (Dd[nn] * ww[..., None]).sum(1)).astype(du[f].dtype)
np.savez_compressed(f'l3_eyes/dna_{OUT}_neutral.npz', **o); np.save(f'l3_eyes/crease_rows_{OUT}.npy', np.array(rows, dtype=object), allow_pickle=True)
print(f'groove row {len(rows[0])} points s {s[rows[0]].min():.2f}..{s[rows[0]].max():.2f}; fold row {len(rows[1])} points s {s[rows[1]].min():.2f}..{s[rows[1]].max():.2f}; carried from zb: {carried}')
print('row spacing along lid mm (groove row) p50/max', np.round(np.percentile(np.linalg.norm(np.diff(P[rows[0]], axis=0), axis=1) * 1000, [50, 100]), 2), ' groove-to-fold row distance mm p10/p50/p90', np.round(np.percentile(cKDTree(P[rows[1]]).query(P[rows[0]])[0] * 1000, [10, 50, 90]), 2))
print('along lid | groove depth mm | fold forward mm | fold down mm | groove row: distance along the skin from the lid edge mm | groove-to-fold row distance mm | points')
for i in range(14):
    a, b = i / 14, (i + 1) / 14; m0 = [v for v in rows[0] if a <= s[v] < b]; m1 = [v for v in rows[1] if a <= s[v] < b]; f = lambda x: f'{np.mean(x):.2f}' if len(x) else ' -  '
    print(f'{a:.2f}-{b:.2f} | {f(D[m0, 1] * 1000)} | {f(-D[m1, 1] * 1000)} | {f(-D[m1, 2] * 1000)} | {f(gd[m0])} | {f(cKDTree(P[rows[1]]).query(P[m0])[0] * 1000) if m0 else ' -  '} | {len(m0)}+{len(m1)}')
Pn = c_(o['P_head_lod0_mesh'].astype(float)); mvd = np.linalg.norm(Pn - P, axis=1) * 1000; print('head points moved', int((mvd > .01).sum()), 'max mm', round(mvd.max(), 2), '; right/left', int(((mvd > .01) & (P[:, 0] < 0)).sum()), int(((mvd > .01) & (P[:, 0] > 0)).sum()))
