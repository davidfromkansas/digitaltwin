"""Lower-nose integrity sub-check: the fit should move the base nose as a smooth warp. Reports displacement roughness
(|d_i - mean of neighbours' d|, mm) and the change in dihedral angle vs the base over the lower nose (tip, alae, nostril rims,
columella). usage: python l1_fit/noseq.py fit.npz"""
import sys, json, numpy as np, scipy.sparse as sp
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; f = np.load(sys.argv[1]); V, V0, bl = f["V"], f["V0"], f["lm_idx"]; Fs = F[FM == 0]; n = len(V0)
skin = np.zeros(n, bool); skin[np.unique(Fs)] = True
E = np.unique(np.sort(np.vstack([Fs[:, [0, 1]], Fs[:, [1, 2]], Fs[:, [2, 0]]]), 1), axis=0)
A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)); A = (A + A.T).tocsr(); W = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
mid = np.where(skin & (np.abs(V0[:, 0]) < 0.004) & (V0[:, 2] > V0[bl[6], 2] - 0.06) & (V0[:, 2] < V0[bl[6], 2]))[0]; tip = V0[mid[np.argmin(V0[mid, 1])]]
R = skin & (np.linalg.norm(V0 - tip, axis=1) < 0.028) & (V0[:, 2] < tip[2] + 0.012)
D = V - V0; r = np.linalg.norm(D - W @ D, axis=1)[R] * 1000
def fn(X): a = np.cross(X[Fs[:, 1]] - X[Fs[:, 0]], X[Fs[:, 2]] - X[Fs[:, 0]]); return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-15)
from collections import defaultdict
em = defaultdict(list)
for fi, t in enumerate(Fs):
    if R[t].all():
        for a, c in ((0, 1), (1, 2), (2, 0)): em[(min(t[a], t[c]), max(t[a], t[c]))].append(fi)
P = np.array([v for v in em.values() if len(v) == 2]); n1, n0 = fn(V), fn(V0)
da = np.degrees(np.abs(np.arccos(np.clip((n1[P[:, 0]] * n1[P[:, 1]]).sum(1), -1, 1)) - np.arccos(np.clip((n0[P[:, 0]] * n0[P[:, 1]]).sum(1), -1, 1))))
rep = dict(verts=int(R.sum()), rough_med_mm=round(float(np.median(r)), 3), rough_p95_mm=round(float(np.percentile(r, 95)), 3), dihedral_change_p95_deg=round(float(np.percentile(da, 95)), 1), dihedral_change_gt30=int((da > 30).sum()))
rep["pass"] = rep["rough_p95_mm"] <= 0.25 and rep["dihedral_change_p95_deg"] <= 20 and rep["dihedral_change_gt30"] <= 5
print(json.dumps(rep))
if len(sys.argv) > 2:
    Ee = np.array([k for k, v in em.items() if len(v) == 2]); bad = Ee[da > 30]; cav = f["cav"] if "cav" in f else np.zeros(n, bool)
    c = V0[bad].mean(1) - tip; print("bad edges rel tip mm (x,y,z):", (c * 1000).round(0)[::3].tolist()); print("in cavity mask", int(cav[bad].any(1).sum()), "of", len(bad))
    np.save("l1_fit/nose_bad_verts.npy", np.unique(bad))
