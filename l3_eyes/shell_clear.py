"""Lid-shadow sheet (eyeshell) and tear line (eyeEdge) must sit in front of the eyeball: where they dip inside it, the eyeball hides them and their shading ends
in a hard straight edge across the eye white. Moves every vertex of those meshes that is closer than CLEAR mm to the eyeball surface (or inside it) out along the
eyeball normal to CLEAR mm. All detail levels. Eyeballs come from the fit54t neutral (fit54u does not change them).
usage: shell_clear.py <neutral_in.npz> <neutral_out.npz> [clear_mm=0.3] [meshes=eyeshell,eyeEdge]"""
import numpy as np, sys
from scipy.spatial import cKDTree
a = sys.argv; CL = (float(a[3]) if len(a) > 3 else 0.3) / 10; MS = (a[4] if len(a) > 4 else 'eyeshell,eyeEdge').split(',')
t = np.load('l3_eyes/dna_fit54t_neutral.npz'); d = dict(np.load(a[1]))
for eye in ('eyeLeft', 'eyeRight'):
    E = t[f'P_{eye}_lod0_mesh'].astype(float); F = t[f'F_{eye}_lod0_mesh']; fn = np.cross(E[F[:, 1]] - E[F[:, 0]], E[F[:, 2]] - E[F[:, 0]]); N = np.zeros_like(E)
    for i in range(3): np.add.at(N, F[:, i], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    if ((E - E.mean(0)) * N).sum(1).mean() < 0: N = -N
    tr = cKDTree(E)
    for k in d:
        if not any(k.startswith(f'P_{m}_lod') for m in MS): continue
        S = d[k].astype(float); dist, j = tr.query(S); sd = ((S - E[j]) * N[j]).sum(1); mv = (dist < 0.5) & (sd < CL)
        S[mv] += N[j[mv]] * (CL - sd[mv])[:, None]; d[k] = S.astype(d[k].dtype)
        if k.endswith('lod0_mesh'): print(eye, k, 'moved', int(mv.sum()), 'of', len(S), 'were inside', int(((dist < 0.5) & (sd < 0)).sum()), 'max move mm', round(float((CL - sd[mv]).max() * 10), 2) if mv.any() else 0)
np.savez_compressed(a[2], **d)
