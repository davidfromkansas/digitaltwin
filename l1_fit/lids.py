"""Eyelid-margin sub-problem: 3D targets for the skin mesh's eye-opening boundary loops from MediaPipe eye contours
in near-frontal frames (median over frames, in mesh space). usage: python l1_fit/lids.py l1_fit/fit.npz"""
import sys, json, cv2, numpy as np
from collections import defaultdict
sys.path.insert(0, "gates"); import face_metrics as fm
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; V = np.load(sys.argv[1])["V"]; Fs = F[FM == 0]
views = json.load(open("l1_fit/all_views.json"))
from scipy.spatial import cKDTree
CLOUD = "--cloudz" in sys.argv; Q = np.load("l1_fit/fused_cloud.npy").astype(np.float64) if CLOUD else None; _qc = {}
UP = {0: [33, 246, 161, 160, 159, 158, 157, 173, 133], 1: [362, 398, 384, 385, 386, 387, 388, 466, 263]}
LO = {0: [33, 7, 163, 144, 145, 153, 154, 155, 133], 1: [362, 382, 381, 380, 374, 373, 390, 249, 263]}
ec = defaultdict(int)
for a, c in ((0, 1), (1, 2), (2, 0)):
    for u, v in zip(Fs[:, a], Fs[:, c]): ec[(min(u, v), max(u, v))] += 1
adj = defaultdict(list)
for (u, v), c in ec.items():
    if c == 1: adj[u].append(v); adj[v].append(u)
seen = set(); loops = []
for s in list(adj):
    if s in seen: continue
    L = [s]; seen.add(s); prev = None; x = s
    while True:
        nx = [y for y in adj[x] if y != prev and y not in seen]
        if not nx: break
        prev, x = x, nx[0]; L.append(x); seen.add(x)
    P = V[L]; ext = P.max(0) - P.min(0)
    if 40 <= len(L) <= 70 and 0.012 < ext[0] < 0.04 and ext[2] < 0.02: loops.append(np.array(L))
print("eye loops", [len(l) for l in loops])
def proj(v, X):
    R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; Xc = (X - t) @ R
    return np.stack([Xc[:, 0] / Xc[:, 2] * fx + cx, Xc[:, 1] / Xc[:, 2] * fy + cy], 1), Xc[:, 2]
def unproj(v, uv, z):
    R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]
    return np.stack([(uv[:, 0] - cx) / fx * z, (uv[:, 1] - cy) / fy * z, z], 1) @ R.T + t
def resample(poly, s):  # poly Nx2, s in [0,1] normalised arc length
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(poly, axis=0), axis=1))]; d /= d[-1]
    return np.stack([np.interp(s, d, poly[:, i]) for i in range(2)], 1)
fr = sorted((abs(x["yaw"]), int(k)) for k, x in views.items()); fr = [f for a, f in fr if a < 6][:40]
T = {i: [] for i in range(len(loops))}; ear = []; rec = []
for f in fr:
    lm = fm.detect_landmarks(cv2.imread(f"{D}/video_{f:06d}.jpg"))
    if lm is None: continue
    e = [np.linalg.norm(lm[UP[k][4]] - lm[LO[k][4]]) / np.linalg.norm(lm[UP[k][0]] - lm[UP[k][-1]]) for k in (0, 1)]
    ear.append(np.mean(e)); rec.append((f, lm))
ear = np.array(ear); med = np.median(ear); print("frames", len(rec), "EAR median", round(float(med), 3), "range", ear.min().round(3), ear.max().round(3))
for (f, lm), e in zip(rec, ear):
    if abs(e - med) > 0.15 * med: continue
    v = views[str(f)]
    for li, L in enumerate(loops):
        uv, z = proj(v, V[L]); k = int(np.argmin([np.linalg.norm(uv.mean(0) - lm[UP[q]].mean(0)) for q in (0, 1)]))
        up, lo = lm[UP[k]].astype(float), lm[LO[k]].astype(float)
        i0, i1 = int(np.argmin(uv[:, 0])), int(np.argmax(uv[:, 0])); n = len(L); tgt = np.zeros((n, 2))
        ca = [(i0 + j) % n for j in range((i1 - i0) % n + 1)]; cb = [(i1 + j) % n for j in range((i0 - i1) % n + 1)][::-1]
        if uv[ca, 1].mean() > uv[cb, 1].mean(): ca, cb = cb, ca  # ca = upper (smaller v)
        for ch, poly in ((ca, up), (cb, lo)):
            p = uv[ch]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s /= s[-1]; tgt[ch] = resample(poly, s)
        if CLOUD:  # depth of the lid margin from the fused scan along each target pixel's ray (the base mesh's own depth is not David's)
            if f not in _qc: quv, qz = proj(v, Q); _qc[f] = (cKDTree(quv), qz)
            tr, qz = _qc[f]; nb = tr.query_ball_point(tgt, 3.0); zc = np.array([np.percentile(qz[i], 30) if len(i) >= 5 else np.nan for i in nb])
            zc = np.where(np.isfinite(zc) & (np.abs(zc - z) < 0.008), zc, np.nan); good = np.isfinite(zc)
            if good.sum() >= n // 2:  # fill gaps around the loop, then smooth along it
                ii_ = np.arange(n); zc = np.interp(ii_, ii_[good], zc[good], period=n); zc = np.convolve(np.r_[zc[-3:], zc, zc[:3]], np.ones(7) / 7, "valid"); z = zc
        T[li].append(unproj(v, tgt, z))
idx = np.concatenate(loops); tg = np.concatenate([np.median(np.array(T[i]), 0) for i in range(len(loops))])
mv = np.linalg.norm(tg - V[idx], axis=1) * 1000; print("frames used", len(T[0]), "lid target move mm median", np.median(mv).round(2), "max", mv.max().round(2))
for i, L in enumerate(loops):
    for nm, P in (("mesh", V[L]), ("target", np.median(np.array(T[i]), 0))):
        print(i, nm, "width mm", round(float(P[:, 0].max() - P[:, 0].min()) * 1000, 1), "height mm", round(float(P[:, 2].max() - P[:, 2].min()) * 1000, 1))
print("target depth shift vs mesh (along view, mm): median", np.median((tg - V[idx])[:, 1]).round(4) * 1000, "p10/p90", (np.percentile((tg - V[idx])[:, 1], [10, 90]) * 1000).round(2))
np.savez("l1_fit/lid_targets.npz", idx=idx, tgt=tg)
