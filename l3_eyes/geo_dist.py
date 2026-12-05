"""Distance along the skin surface (mm, on the edited lids l3_eyes/V_lids.npy) from the eye-opening edge of the mesh, per skin vertex, out to 12 mm. Straight-line distance
cuts through the lid's thickness and reaches the front skin; this follows the surface, so it separates the lid rim (wraps from the hidden edge to the lash line) from the lid front.
Writes l3_eyes/geo_dist.npy (all head vertices, 99 where not reached)."""
import numpy as np, collections, heapq
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T, M = g['V'].astype(float) * 1000, g['T'], g['M']; V = np.load('l3_eyes/V_lids.npy') * 1000
ec = collections.Counter(); adj = collections.defaultdict(set)
for tri in T[M == 0]:
    for i, j in ((0, 1), (1, 2), (2, 0)): p, q = int(tri[i]), int(tri[j]); ec[(min(p, q), max(p, q))] += 1; adj[p].add(q); adj[q].add(p)
bv = sorted({v for e, c in ec.items() if c == 1 for v in e}); D = np.full(len(V), 99.0); h = []
for m in (3, 4):
    E = V0[np.unique(T[M == m])].mean(0)
    for v in bv:
        if abs(V0[v, 0] - E[0]) < 22 and abs(V0[v, 2] - E[2]) < 14 and V0[v, 1] < -95: D[v] = 0; h.append((0.0, v))
heapq.heapify(h)
while h:
    d, v = heapq.heappop(h)
    if d > D[v] or d > 12: continue
    for u in adj[v]:
        nd = d + np.linalg.norm(V[u] - V[v])
        if nd < D[u]: D[u] = nd; heapq.heappush(h, (nd, u))
np.save('l3_eyes/geo_dist.npy', D); print('verts within 12 mm', int((D < 12).sum()))
