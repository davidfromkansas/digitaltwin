"""Lid-only mask study for the next build (no build, nothing written): how far from the lid edge the Kelvin lid change has to reach, and what each cut-off leaves in the 22-30 mm ring (lower brow, upper cheek) David accepted.
Distance is measured along the skin from the lid opening's rim, not as a radius from the eye centre. Right eye; the left is its mirror. usage: ring_mask.py"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
Vu = c_(np.load('l3_eyes/dna_fit54u_neutral.npz')['P_head_lod0_mesh'].astype(float)); zn = np.load('l3_eyes/dna_fit54zn0_neutral.npz'); P = c_(zn['P_head_lod0_mesh'].astype(float)); F = np.load('l3_eyes/dna_fit54t_neutral.npz')['F_head_lod0_mesh']
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T0, M = g['V'].astype(float), g['T'], g['M']; Vt = c_(np.load('l3_eyes/dna_fit54t_neutral.npz')['P_head_lod0_mesh'].astype(float)); eD0 = V0[np.unique(T0[M == 4])].mean(0); r0 = np.linalg.norm(Vt - eD0, axis=1) < .03; eD = eD0 + (Vu[r0] - Vt[r0]).mean(0)
e = np.vstack([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]); e = e[e[:, 0] != e[:, 1]]; W = coo_matrix((np.linalg.norm(Vu[e[:, 0]] - Vu[e[:, 1]], axis=1), (e[:, 0], e[:, 1])), shape=(len(P), len(P))).tocsr(); W = W.maximum(W.T)
E = c_(zn['P_eyeEdge_lod0_mesh'].astype(float)); E = E[E[:, 0] < 0]; gd = dijkstra(W, indices=np.unique(cKDTree(P).query(E)[1]), min_only=True) * 1000; r = np.linalg.norm(Vu - eD, axis=1) * 1000; off = (P - Vu) * 1000; m = np.linalg.norm(off, axis=1)
t = np.clip((r - 15) / 15, 0, 1); w_old = 1 - t * t * (3 - 2 * t); ring = (r > 22) & (r < 30); lid = gd < 8; print('now: ring 22-30 mm differs p50/p95/max', np.round(np.percentile(m[ring], [50, 95, 100]), 2), '; points in ring', int(ring.sum()), '; ring points: distance along skin from the rim p5/p50/p95', np.round(np.percentile(gd[ring], [5, 50, 95]), 1))
print('where the lid change is large (>1 mm): distance along skin from the rim p50/p90/p99/max', np.round(np.percentile(gd[(m > 1) & (r < 30)], [50, 90, 99, 100]), 1), '; radius p50/p90/max', np.round(np.percentile(r[(m > 1) & (r < 30)], [50, 90, 100]), 1))
print('cut-off (full to / zero at, mm along skin) | ring 22-30 left p50/p95/max mm | lid zone (<8 mm from rim) kept, min share | largest step between neighbours mm')
for g0, g1 in ((8, 14), (10, 16), (10, 18), (12, 18), (12, 20), (14, 22)):
    k = 1 - ss((gd - g0) / (g1 - g0)); n = m * k; st = np.abs(np.linalg.norm(off[e[:, 0]] * k[e[:, 0], None] - off[e[:, 1]] * k[e[:, 1], None], axis=1)); loc = (r[e[:, 0]] < 35)
    print(f'{g0:2d} / {g1:2d} | {np.percentile(n[ring], 50):.2f} / {np.percentile(n[ring], 95):.2f} / {n[ring].max():.2f} | {k[lid & (r < 30)].min():.2f} | {st[loc].max():.2f} (now {np.linalg.norm(off[e[:, 0]] - off[e[:, 1]], axis=1)[loc].max():.2f})')
for R0, R1 in ((12, 22), (14, 22)):
    t = np.clip((r - R0) / (R1 - R0), 0, 1); k = (1 - t * t * (3 - 2 * t)) / np.maximum(w_old, 1e-6); k = np.where(w_old > 1e-6, np.minimum(k, 1), 0); n = m * k; print(f'radius {R0}-{R1} instead of 15-30 | ring left {np.percentile(n[ring], 50):.2f} / {np.percentile(n[ring], 95):.2f} / {n[ring].max():.2f} | lid zone kept min {k[lid & (r < 30)].min():.2f}')
print('ring points by distance along skin from the rim: <8 mm', round(float((gd[ring] < 8).mean()), 2), ' 8-12', round(float(((gd[ring] >= 8) & (gd[ring] < 12)).mean()), 2), ' 12-20', round(float(((gd[ring] >= 12) & (gd[ring] < 20)).mean()), 2), ' >20', round(float((gd[ring] >= 20).mean()), 2))
for a, b in ((0, 8), (8, 12), (12, 20), (20, 99)): q = ring & (gd >= a) & (gd < b); print(f'  ring points {a}-{b} mm from rim: now differ p50/max', np.round(np.percentile(m[q], [50, 100]), 2), ' with 12/20 cut-off', np.round(np.percentile((m * (1 - ss((gd - 12) / 8)))[q], [50, 100]), 2))
