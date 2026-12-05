"""How far a preset-based build's face is from David's fit54u shape. usage: preset_shape_err.py export/mh_presets/<name>_face.npz [fit tag to compare against, default fit54u]
Vertices are paired by material + UV (FBX import order differs), build is rigidly aligned (no scale) to fit54u on the skin, distances in mm."""
import numpy as np, sys
from scipy.spatial import cKDTree
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100
h = np.load(sys.argv[1]); k = [x[:-2] for x in h.files if x.endswith('_V')][0]; W, U, UW, MW = h[k + '_V'].astype(float), h[k + '_T'], h[k + '_UV'], h[k + '_M']
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T0, M, UV0 = g['V'].astype(float), g['T'], g['M'], g['UV']
Vt = c_(np.load('l3_eyes/dna_fit54t_neutral.npz')['P_head_lod0_mesh'].astype(float)); Vu = c_(np.load(f'l3_eyes/dna_{sys.argv[2] if len(sys.argv) > 2 else "fit54u"}_neutral.npz')['P_head_lod0_mesh'].astype(float))
def key(T, UV, Mm, m):
    f = Mm == m; return {(round(u, 5), round(v, 5)): i for i, (u, v) in zip(T[f].ravel(), UV[f].reshape(-1, 2))}
a, b = key(T0, UV0, M, 0), key(U, UW, MW, 0); ks = [q for q in a if q in b]; ia = np.array([a[q] for q in ks]); ib = np.array([b[q] for q in ks]); _, u = np.unique(ia, return_index=True); ia, ib = ia[u], ib[u]
d, j = cKDTree(Vt).query(V0[ia]); A = Vu[j]; B = W[ib]; print('paired skin verts', len(ia), 'map err mm', round(d.max() * 1000, 3))
def rigid(B, A, m):
    cb, ca = B[m].mean(0), A[m].mean(0); H = (B[m] - cb).T @ (A[m] - ca); u, s, vt = np.linalg.svd(H); R = vt.T @ u.T
    if np.linalg.det(R) < 0: vt[-1] *= -1; R = vt.T @ u.T
    return (B - cb) @ R.T + ca
face = (A[:, 1] < np.percentile(A[:, 1], 40)) & (A[:, 2] > np.percentile(A[:, 2], 35)); B = rigid(B, A, face); e = np.linalg.norm(B - A, axis=1) * 1000; P = lambda m: np.round(np.percentile(e[m], [50, 95, 100]), 2)
print('front face mm p50/p95/max', P(face)); print('width (ear to ear, mm): ours', round(np.ptp(A[:, 0]) * 1000, 1), 'build', round(np.ptp(B[:, 0]) * 1000, 1)); print('face width at cheek: ours', round(np.ptp(A[face, 0]) * 1000, 1), 'build', round(np.ptp(B[face, 0]) * 1000, 1))
for nm, m in (('L eye', 3), ('R eye', 4)):
    ec = V0[np.unique(T0[M == m])].mean(0); r = np.linalg.norm(V0[ia] - ec, axis=1) < .022; print(nm, 'lids within 22mm: p50/p95/max', P(r), 'mean offset mm', np.round((B[r] - A[r]).mean(0) * 1000, 2))
np.savez(sys.argv[1].replace('.npz', '_err.npz'), A=A, B=B, e=e, ia=ia)
