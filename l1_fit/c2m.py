"""cloud->mesh distance by region (catches scan surface the mesh never reached). usage: python l1_fit/c2m.py fit.npz"""
import sys, json, numpy as np
from scipy.spatial import cKDTree
f = np.load(sys.argv[1]); V, bl = f["V"], f["lm_idx"]; Q = np.load("l1_fit/fused_cloud.npy").astype(float)
b = np.load("l1_fit/base.npz"); Fs = b["F"][b["FM"] == 0]; rng = np.random.default_rng(0)
w = rng.random((len(Fs) * 8, 3)); w /= w.sum(1, keepdims=True); T = np.repeat(Fs, 8, 0); ts = cKDTree((V[T] * w[:, :, None]).sum(1)); tq = cKDTree(Q); rep = {}
for nm, ks, r in (("nose", [1, 2, 129, 358, 6], 0.018), ("mouth", [0, 17, 61, 291], 0.016), ("eyeL", [33, 133], 0.014), ("eyeR", [362, 263], 0.014), ("cheeks", [50, 280], 0.02), ("forehead", [9], 0.025), ("chin", [199], 0.018)):
    i = np.unique(np.concatenate([tq.query_ball_point(V[bl[k]], r) for k in ks])).astype(int); d, _ = ts.query(Q[i], workers=-1)
    rep[nm] = [round(float(x) * 1000, 2) for x in np.percentile(d, [50, 90])]
print(json.dumps(rep))
