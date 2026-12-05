"""Tear line (eyeEdge) re-seated on the lid rim: on fit54u it had drifted a median 1 mm (max 3.6) off the lid skin (fit54t: 0.34 mm), so it showed as a pale wet band on the
eye white under the iris. Each tear-line vertex keeps the offset it has in fit54t from its 4 nearest head vertices, applied to where those head vertices are now. All detail levels.
usage: edge_follow.py <neutral_in.npz> <neutral_out.npz>"""
import numpy as np, sys
from scipy.spatial import cKDTree
t = np.load('l3_eyes/dna_fit54t_neutral.npz'); d = dict(np.load(sys.argv[1]))
for k in list(d):
    if not k.startswith('P_eyeEdge_lod'): continue
    hk = k.replace('eyeEdge', 'head')
    if hk not in d: continue
    Ht, Hu, St = t[hk].astype(float), d[hk].astype(float), t[k].astype(float)
    dist, j = cKDTree(Ht).query(St, k=4); w = 1 / (dist + 1e-3) ** 2; w /= w.sum(1, keepdims=True)
    S = (w[..., None] * (Hu[j] + (St[:, None] - Ht[j]))).sum(1)
    du = cKDTree(Hu).query(S)[0]; d0 = cKDTree(Hu).query(d[k].astype(float))[0]
    print(k, 'dist to lid mm p50/max before', (np.percentile(d0, [50, 100]) * 10).round(2), 'after', (np.percentile(du, [50, 100]) * 10).round(2), 'moved max mm', round(float(np.abs(S - d[k]).max() * 10), 2))
    d[k] = S.astype(d[k].dtype)
np.savez_compressed(sys.argv[2], **d)
