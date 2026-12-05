"""Upper lids without a fold (edit of the fit54 shape; render-only until accepted). David has no eyelid crease: the skin runs from the brow straight down to the lash line.
The fit54 mesh has the MetaHuman crease (skin tucks in ~3 mm above the lid edge, then a 3 mm lid platform) and its lid edge sits 2-3 mm higher than the capture's lid landmarks.
Per eye:
 1. drop: the whole upper lid (edge, platform, crease, skin above) moves down by d(s) mm from l3_eyes/lid_profile.json (fit_lids.py; s = position along the eye, 0 at the x<0
    corner). Full amount up to 4 mm above the lid edge, fading to 0 at 16 mm. Near the corners the drop is capped at the local opening height, so the opening
    closes there instead (the capture's opening is 2-5 mm shorter than the mesh's, and no pink inner corner shows in it). Vertices keep their distance from the eyeball centre, so the lid slides over the eyeball.
 1b. lower lid: moved by dl(s) from the same file (under 1 mm).
 2. no fold: the skin between 0.3 and `top` mm above the lid edge is relaxed (each vertex to the mean of its neighbours, `it` rounds), which pulls the crease out flat, and is kept
    at least 1 + puff*bump mm off the eyeball so the lid stays full instead of sinking in.
Lash cards follow the skin under their root. Writes l3_eyes/V_lids.npy (all head vertices, m). usage: make_lids.py [puff=1.0] [top=13] [it=80]"""
import numpy as np, sys, collections, json, os
from scipy.spatial import cKDTree
a = [float(x) for x in sys.argv[1:]]; puff, top, it = (a + [1.0, 13, 80][len(a):]); PROF = json.load(open('l3_eyes/lid_profile.json')) if os.path.exists('l3_eyes/lid_profile.json') else None
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T, M = g['V'].astype(float) * 1000, g['T'], g['M']; V = V0.copy(); sk = np.unique(T[M == 0])
ec = collections.Counter(); adj = collections.defaultdict(set)
for tri in T[M == 0]:
    for i, j in ((0, 1), (1, 2), (2, 0)): p, q = int(tri[i]), int(tri[j]); ec[(min(p, q), max(p, q))] += 1; adj[p].add(q); adj[q].add(p)
bv = sorted({v for e, c in ec.items() if c == 1 for v in e}); sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
for name, m in (('pos', 3), ('neg', 4)):
    P = V0[np.unique(T[M == m])]; x = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; C = x[:3]; rad = np.sqrt(x[3] + C @ C)
    loop = np.array([v for v in bv if abs(V0[v, 0] - C[0]) < 22 and abs(V0[v, 2] - C[2]) < 14 and V0[v, 1] < -95]); L = V0[loop]; c0, c1 = L[np.argmin(L[:, 0])], L[np.argmax(L[:, 0])]
    sL = (L[:, 0] - c0[0]) / (c1[0] - c0[0]); upL = L[:, 2] > c0[2] + (c1[2] - c0[2]) * sL; o = np.argsort(sL[upL]); es, ez = sL[upL][o], L[upL, 2][o]          # upper lid edge z(s)
    reg = sk[(np.abs(V0[sk, 0] - C[0]) < 30) & (np.abs(V0[sk, 2] - C[2]) < 30) & (V0[sk, 1] < -95)]; s = (V0[reg, 0] - c0[0]) / (c1[0] - c0[0]); sc = np.clip(s, 0, 1)
    h = V0[reg, 2] - np.interp(sc, es, ez); upper = V0[reg, 2] > c0[2] + (c1[2] - c0[2]) * sc; edge = np.minimum(s, 1 - s)
    if PROF:
        lo = ~upL; o2 = np.argsort(sL[lo]); gap = np.maximum(np.interp(sc, es, ez) - np.interp(sc, sL[lo][o2], L[lo, 2][o2]) - 0.3, 0)     # the upper edge never passes the lower edge: towards the
        q = PROF[name]; w = np.where(upper, sm((edge + 0.06) / 0.08) * (1 - sm((h - 4) / 12)), 0); d = np.minimum(np.interp(sc, q['s'], q['d']), 0.7 * gap) * w   # corners the opening closes instead
        p = V[reg] - np.c_[0 * d, 0 * d, d]; r0 = np.linalg.norm(V[reg] - C, axis=1, keepdims=True); qv = p - C; V[reg] = np.where(d[:, None] > 0, C + qv * r0 / np.linalg.norm(qv, axis=1, keepdims=True), V[reg])
    if PROF and 'dl' in PROF[name]:      # lower lid: moved by dl(s) mm (positive = down), full amount to 4 mm below its edge, fading to 0 at 14 mm
        o2 = np.argsort(sL[~upL]); hl = np.interp(sc, sL[~upL][o2], L[~upL, 2][o2]) - V0[reg, 2]; w = np.where(~upper, sm((edge + 0.02) / 0.08) * (1 - sm((hl - 4) / 10)), 0); d = np.interp(sc, PROF[name]['s'], PROF[name]['dl']) * w
        p = V[reg] - np.c_[0 * d, 0 * d, d]; r0 = np.linalg.norm(V[reg] - C, axis=1, keepdims=True); qv = p - C; V[reg] = np.where(d[:, None] != 0, C + qv * r0 / np.linalg.norm(qv, axis=1, keepdims=True), V[reg])
    if it:
        h1 = V[reg, 2] - np.interp(sc, es, ez - (np.interp(es, PROF[name]['s'], PROF[name]['d']) if PROF else 0)); dist0 = np.linalg.norm(V[reg] - C, axis=1) - rad
        ws = np.where(upper & (dist0 > float(os.environ.get('DMIN', 0.9))), sm((h1 + 1.0) / 1.0) * (1 - sm((h1 - top + 4) / 4)) * sm((edge + 0.12) / 0.12), 0); idx = reg[ws > 0.01]; ws = ws[ws > 0.01]; nb = [list(adj[v]) for v in idx]
        bump = np.sin(np.pi * np.clip((V[idx, 2] - np.interp(np.clip((V0[idx, 0] - c0[0]) / (c1[0] - c0[0]), 0, 1), es, ez)) / top, 0, 1)) ** 2
        for _ in range(int(it)):
            tgt = np.array([V[n].mean(0) for n in nb]); V[idx] += ws[:, None] * 0.7 * (tgt - V[idx]); qv = V[idx] - C; r = np.linalg.norm(qv, axis=1); need = rad + 1.0 + puff * bump * ws
            V[idx] = C + qv * (np.maximum(r, need) / r)[:, None]
        t = T[M == 0]; n = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); cen = V[t].mean(1) - C; dd = np.linalg.norm(cen, axis=1); sel = np.isin(t, idx).any(1) & (dd > rad + 0.3); dot = (n * cen).sum(1)[sel]
        print(name, 'folded-back triangles (facing the eyeball) in the relaxed area', int((dot * np.sign(dot.mean()) < 0).sum()), 'of', int(sel.sum()))
        print(name, 'relaxed verts', len(idx), 'max move mm', round(float(np.linalg.norm(V[idx] - V0[idx], axis=1).max()), 2))
D = V - V0; tr = cKDTree(V0[sk]); par = {}
def f(x):
    while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
    return x
for tri in T[M == 6]:
    r = f(int(tri[0]))
    for b in tri[1:]: par[f(int(b))] = r
cards = collections.defaultdict(list)
for v in par: cards[f(v)].append(v)
for vs in cards.values():
    d, j = tr.query(V0[vs]); D[vs] = D[sk[j[np.argmin(d)]]]
np.save('l3_eyes/V_lids.npy', (V0 + D) / 1000); print('skin verts moved', int((np.abs(D[sk]).sum(1) > 1e-3).sum()), 'max move mm', round(float(np.linalg.norm(D, axis=1).max()), 2))
