"""Our lash strands, carried onto MetaHuman's groom source head (SKM_Groom_Head_Legacy02), so Unreal can bind them the way it binds stock grooms: roots are tied to the right lid triangle on the stock head
(open lid, no fold) and transferred to David's head triangle-for-triangle, instead of each root picking its nearest triangle on David's narrow folded lid (which can be the fold or the other lid: the broken closed-eye pieces).
Each strand: upper or lower by root height against its eyeball centre; root triangle = nearest head-skin triangle of that lid (upper: triangle centre above the eye centre on the STOCK head, lower: below);
the strand is rebuilt in that triangle's frame on the stock head, root on the surface. Triangles correspond by index (same topology, checked by UV).
usage: lash_to_groomhead.py [in=l5_groom/lash_groom.npz] [out=l5_groom/lash_groom_mh.npz]"""
import numpy as np, sys
from scipy.spatial import cKDTree
a = sys.argv[1:]; src = a[0] if a else 'l5_groom/lash_groom.npz'; dst = a[1] if len(a) > 1 else 'l5_groom/lash_groom_mh.npz'
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T0, M, UV0 = g['V'].astype(float), g['T'], g['M'], g['UV']; h = np.load('export/mh_presets/groomhead.npz'); k = [x[:-2] for x in h.files if x.endswith('_V')][0]; W, U, UW, MW = h[k + '_V'].astype(float), h[k + '_T'], h[k + '_UV'], h[k + '_M']
# David's head: fit54u neutral (the head Unreal shows), triangles from the fit54t file (same topology); its UVs come from head_uv.npz (fit54t shape) by matching triangle centres on fit54t
T = np.load('l3_eyes/dna_fit54t_neutral.npz')['F_head_lod0_mesh']; Vt = c_(np.load('l3_eyes/dna_fit54t_neutral.npz')['P_head_lod0_mesh'].astype(float)); V = c_(np.load('l3_eyes/dna_fit54u_neutral.npz')['P_head_lod0_mesh'].astype(float))
s0 = np.where(M == 0)[0]; d, j = cKDTree(V0[T0[s0]].mean(1)).query(Vt[T].mean(1)); print('fit54t triangle match mm max', d.max() * 1000); j0 = s0[j]
# corner order: our triangle corners -> head_uv corners by position, then -> stock triangle (nearest UV centre) corners by UV
sw = np.where(MW == 0)[0]; d2, j2 = cKDTree(UW[sw].mean(1)).query(UV0[j0].mean(1)); print('uv match p50/p99', np.median(d2), np.percentile(d2, 99)); jw = sw[j2]
def stock_tri(i):
    uv = UV0[j0[i]][[int(np.argmin(np.linalg.norm(V0[T0[j0[i]]] - Vt[T[i]][c], axis=1))) for c in range(3)]]; return U[jw[i]][[int(np.argmin(np.linalg.norm(UW[jw[i]] - uv[c], axis=1))) for c in range(3)]]
L = np.load(src); S = L['STR'].astype(float); print('strands', S.shape); sk = np.arange(len(T)); C = V[T].mean(1); CW = W[U[jw]].mean(1)
eye = {s: (V0[np.unique(T0[M == m])].mean(0), W[np.unique(U[MW == m])].mean(0)) for s, m in ((0, 3), (1, 4))}
def frame(P, t):
    p = P[t].copy(); e = p[1] - p[0]; e /= np.linalg.norm(e); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); return np.stack([e, n, np.cross(e, n)], 1), p
dl, _ = cKDTree(W[np.unique(U[MW == 6])]).query(CW); NEAR = float(__import__('os').environ.get('LASH_NEAR', 1.5)) / 1000      # root triangles must lie within NEAR mm of the stock head's lash line (lid margin), not on the lid skin above it
th = np.radians(float(__import__('os').environ.get('LASH_DROOP', 0))); RX = np.array([[1, 0, 0], [0, np.cos(th), -np.sin(th)], [0, np.sin(th), np.cos(th)]])      # LASH_DROOP degrees: strands turned downward about the left-right axis on David's head, so they leave under the lid fold instead of through it
E_ = __import__('os').environ; LEN = float(E_.get('LASH_LEN', 1)); CLR = float(E_.get('LASH_CLEAR', 0)) / 1000; EVEN = float(E_.get('LASH_EVEN', 0))      # LASH_LEN: length x; LASH_CLEAR mm: strands that pass under David's skin (the lid fold) further than 4 mm... see inside(); LASH_EVEN 0-1: pull lengths toward the median
N = np.cross(V[T][:, 1] - V[T][:, 0], V[T][:, 2] - V[T][:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; N *= np.sign(np.median((N * (C - V.mean(0))).sum(1)))
def inside(P, jroot):      # points of a strand that lie under David's skin: behind the nearest skin triangle that is not next to the root (the lid margin itself), within 3 mm
    d, j = tree.query(P, k=8); m = np.zeros(len(P), bool)
    for i in range(len(P)):
        for dd, jj in zip(d[i], j[i]):
            if np.linalg.norm(C[jj] - C[jroot]) < .0012: continue
            m[i] = dd < .003 and (P[i] - C[jj]) @ N[jj] < CLR; break
    return m
lens = np.linalg.norm(np.diff(S, axis=1), axis=2).sum(1); med = np.median(lens); nfix = ncut = 0
tree = cKDTree(C); out = []; nup = 0; dmax = []
for s in S:
    r = s[0]; ei = min(eye, key=lambda i: np.linalg.norm(eye[i][0] - r)); up = r[2] > eye[ei][0][2] - .0005; nup += up; d, j = tree.query(r, k=400)
    ok = [(dd, jj) for dd, jj in zip(d, j) if (CW[jj][2] > eye[ei][1][2]) == up and dl[jj] < NEAR and abs(CW[jj][0] - eye[ei][1][0]) < .03] or list(zip(d, j)); dd, jj = ok[0]; dmax.append(dd)
    Fo, po = frame(V, T[jj]); Fs, ps = frame(W, stock_tri(jj))
    # barycentric coordinates of the root's projection on our triangle (clamped), origin on both triangles
    v0, v1, v2 = po[1] - po[0], po[2] - po[0], r - po[0]; A = np.array([[v0 @ v0, v0 @ v1], [v0 @ v1, v1 @ v1]]); b = np.linalg.solve(A, [v2 @ v0, v2 @ v1]); b = np.clip(b, 0, 1); b /= max(1, b.sum())
    oo = po[0] + b[0] * v0 + b[1] * v1; os_ = ps[0] + b[0] * (ps[1] - ps[0]) + b[1] * (ps[2] - ps[0]); 
    rel = (s - r) * LEN * (1 + EVEN * (med / max(np.linalg.norm(np.diff(s, axis=0), axis=1).sum(), 1e-9) - 1)); loc = rel @ RX.T
    if 'LASH_CLEAR' in E_:      # turn the strand further down in 6 degree steps until it clears the skin; if it never does, cut it at the first point under the skin
        for kk in range(7):
            a2 = np.radians(6 * kk); R2 = np.array([[1, 0, 0], [0, np.cos(a2), -np.sin(a2)], [0, np.sin(a2), np.cos(a2)]]); cand = (rel @ RX.T) @ R2.T; m = inside(oo + cand[1:], jj)
            if not m.any(): loc = cand; nfix += kk > 0; break
        else:
            m = inside(oo + loc[1:], jj); f = (int(np.argmax(m)) + .5) / (len(loc) - 1); loc = loc * f; ncut += 1
    out.append(os_ + loc @ Fo @ Fs.T)
out = np.array(out); print('turned down further', nfix, 'cut', ncut); print('upper/lower', nup, len(S) - nup, 'root->triangle mm p50/max', np.median(dmax) * 1000, max(dmax) * 1000); np.savez(dst, STR=out.astype(np.float32), RAD=L['RAD'])
