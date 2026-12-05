"""L1 fit: reshape the base MetaHuman head (take-1 fit, keeps topology/rig) to take-6 neutral depth clouds.
Landmark-guided rigid alignment of views + Laplacian-regularised non-rigid ICP. Output: l1_fit/fit.npz (V_new)."""
import os, sys, json, cv2, numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import spsolve, factorized
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, "gates"); import face_metrics as fm
VIEWS = [65, 201, 429, 265, 495]
b = np.load("l1_fit/base.npz"); V0, N0, F, FM, VIS = b["V"], b["N"], b["F"], b["FM"], b["vis"]
mats = json.load(open("l1_fit/base.json"))["mats"]; n = len(V0)

def umeyama(A, B):  # rigid A->B
    ca, cb = A.mean(0), B.mean(0); H = (A - ca).T @ (B - cb); U, S, Vt = np.linalg.svd(H)
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); R = Vt.T @ D @ U.T
    return R, cb - R @ ca

# --- base landmarks: MediaPipe on clay render -> nearest visible skin vertex
skin_f = FM == 0; skin_v = np.zeros(n, bool); skin_v[np.unique(F[skin_f])] = True
P2 = np.load("l1_fit/base_proj.npy"); img = cv2.imread("l1_fit/base_front.png"); lm = fm.detect_landmarks(img)
px = np.stack([P2[:, 0] * 720, (1 - P2[:, 1]) * 1280], 1)
front = skin_v & (N0[:, 1] < -0.05) & VIS
idx = np.where(front)[0]; t2 = cKDTree(px[idx])
bl = np.full(len(lm), -1)
for k, p in enumerate(lm):
    c = t2.query_ball_point(p, 4.0)
    if c:
        c = idx[c]; c = c[V0[c, 1] < V0[c, 1].min() + 0.004]; bl[k] = c[np.argmin(np.linalg.norm(px[c] - p, axis=1))]
print("base landmarks mapped", (bl >= 0).sum(), "/", len(lm))

# --- load clouds, drop hair/dark + background points
clouds = {}
for f in VIEWS:
    c = np.load(f"l1_fit/cloud_{f}.npz"); P, C, L = c["P"], c["C"].astype(np.float32), c["L"]
    hsv = cv2.cvtColor(C.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2HSV).reshape(-1, 3)
    keep = hsv[:, 2] > 95
    zf = np.median(P[:, 2]); lv = np.abs(L[:, 2] - zf) < 0.07
    clouds[f] = dict(P=P[keep].astype(np.float64), L=L.astype(np.float64), lv=lv)
OVAL = set([10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109])
inner = np.array([k for k in range(468) if k not in OVAL])

# --- front cloud -> mesh frame
cf = clouds[65]; use = inner[(bl[inner] >= 0) & cf["lv"][inner]]
R, t = umeyama(cf["L"][use], V0[bl[use]])
def to_mesh(X): return X @ R.T + t
POSE = {65: (R.copy(), t.copy())}
Lf = to_mesh(cf["L"]); merged = [to_mesh(cf["P"])]; tree_f = cKDTree(merged[0])
print("front rigid landmark rms mm", round(float(np.sqrt(((Lf[use] - V0[bl[use]]) ** 2).sum(1).mean()) * 1000), 2))
# --- side clouds -> front cloud (landmarks then trimmed ICP)
for f in VIEWS[1:]:
    c = clouds[f]; u = inner[c["lv"][inner] & cf["lv"][inner]]
    Rs, ts = umeyama(to_mesh(c["L"][u]), Lf[u]); X = to_mesh(c["P"]) @ Rs.T + ts
    for it in range(25):
        d, j = tree_f.query(X[::4]); m = d < np.percentile(d, 60)
        Ri, ti = umeyama(X[::4][m], merged[0][j[m]]); X = X @ Ri.T + ti
    d, _ = tree_f.query(X); print(f"view {f}: icp median residual mm", round(float(np.median(d[d < 0.01])) * 1000, 2), "overlap", round(float((d < 0.004).mean()), 2))
    merged.append(X)
    A_ = np.c_[c['P'][:2000], np.ones(2000)]; sol = np.linalg.lstsq(A_, X[:2000], rcond=None)[0]; POSE[f] = (sol[:3].T.copy(), sol[3].copy())
Q = np.vstack(merged); 
# voxel downsample 1 mm
key = np.unique(np.round(Q / 0.001).astype(np.int64), axis=0, return_index=True)[1]; Q = Q[key]; tq = cKDTree(Q)
np.save("l1_fit/merged_cloud.npy", Q); print("merged cloud", len(Q))

# --- Laplacian over all edges
E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.unique(np.sort(E, 1), axis=0)
_el = np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1); _w = np.clip((np.median(_el) / np.maximum(_el, 1e-9)) ** 2, 0.25, float(os.environ.get('WCLIP', 200))) if os.environ.get('ELW', '1') == '1' else np.ones(len(E))  # short edges are stiffer: stops fine regions (lids, lips, nostrils) folding
print('edge len median mm', round(float(np.median(_el)) * 1000, 2), 'p5', round(float(np.percentile(_el, 5)) * 1000, 2))
A = sp.coo_matrix((_w, (E[:, 0], E[:, 1])), shape=(n, n)); A = (A + A.T).tocsr()
deg = np.asarray(A.sum(1)).ravel(); Lap = sp.diags(deg) - A
_nk = float(os.environ.get('NOSEK', 1))
if _nk != 1:  # lower nose is poorly observed by depth: keep it locally stiff so it moves as a near-rigid piece of the base nose
    _mm = np.where(skin_v & (np.abs(V0[:, 0]) < 0.004))[0]; _tip = V0[_mm[np.argmin(V0[_mm, 1])]]
    _d = np.linalg.norm(V0 - _tip, axis=1); _k = 1 + (_nk - 1) * np.clip((0.028 - _d) / 0.010, 0, 1) * (V0[:, 2] < _tip[2] + 0.012)
    Lap = sp.diags(np.sqrt(_k)) @ Lap; print('nose stiff verts', int((_k > 1).sum()), 'tip', (_tip * 1000).round(0))
_mm = np.where(skin_v & (np.abs(V0[:, 0]) < 0.004))[0]; _tip = V0[_mm[np.argmin(V0[_mm, 1])]]; NR = (np.linalg.norm(V0 - _tip, axis=1) < float(os.environ.get('NOSER', 0.026))) & (V0[:, 2] < _tip[2] + 0.010)
ncomp, comp = connected_components(A, directed=False)
skin_comp = np.bincount(comp[skin_v]).argmax(); S = comp == skin_comp
print("components", ncomp, "skin verts", S.sum())

KEY = [33, 133, 362, 263, 1, 2, 98, 327, 61, 291, 0, 17, 168, 6, 197, 4]
if '--lm3d' in sys.argv: KEY += [129, 358, 48, 278, 64, 294, 94, 19, 5, 195, 13, 14, 37, 267, 84, 314, 9, 70, 300, 105, 334, 107, 336, 50, 280, 205, 425, 199, 175]
def vnormals(X):
    fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); N = np.zeros_like(X)
    for i in range(3): np.add.at(N, F[:, i], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
# rigid ICP refinement of the whole cloud onto the base face (front-facing skin)
ff = np.where(S & (N0[:, 1] < -0.3) & (V0[:, 2] > V0[bl[152], 2] - 0.01))[0]
Rg, tg = np.eye(3), np.zeros(3)
for it in range(30):
    Qt = Q @ Rg.T + tg; d, j = cKDTree(Qt).query(V0[ff]); m = d < np.percentile(d, 70)
    Ri, ti = umeyama(Qt[j[m]], V0[ff][m]); Rg, tg = Ri @ Rg, Ri @ tg + ti
Q = Q @ Rg.T + tg; Lf = Lf @ Rg.T + tg; POSE = {k: (Rg @ a, Rg @ b_ + tg) for k, (a, b_) in POSE.items()}
json.dump({str(k): {"R": a.tolist(), "t": b_.tolist(), "K": np.load(f"l1_fit/cloud_{k}.npz")["K"].tolist()} for k, (a, b_) in POSE.items()}, open("l1_fit/views.json", "w"))
tq = cKDTree(Q); np.save("l1_fit/merged_cloud.npy", Q)
import os
if os.path.exists("l1_fit/fused_cloud.npy") and "--fused" in sys.argv:
    Q = np.load("l1_fit/fused_cloud.npy").astype(np.float64); tq = cKDTree(Q); print("using fused cloud", len(Q))
if os.path.exists("l1_fit/lm3d.npz") and "--lm3d" in sys.argv:  # multi-frame landmarks lifted onto the fused cloud
    _l = np.load("l1_fit/lm3d.npz"); Lf = np.where(_l["ok"][:, None], _l["P"], Lf); cf["lv"] = _l["ok"] & (_l["spread"] < 0.001); print("lm3d landmarks", int(cf["lv"].sum()))
KEY = [k for k in KEY if k not in (4, 5, 19, 94, 195, 197)]  # MediaPipe mislocates the midline lower nose on the untextured base render
if "--lm3d" in sys.argv:  # nose tip and subnasale are paired geometrically (frontmost / most recessed midline point) instead
    _c = np.load('l1_fit/cavity_mask.npy'); _mid = np.where(S & ~_c & (np.abs(V0[:, 0]) < 0.004) & (N0[:, 1] < 0.3) & (V0[:, 2] > V0[bl[6], 2] - 0.06) & (V0[:, 2] < V0[bl[6], 2]))[0]
    it_ = _mid[np.argmin(V0[_mid, 1])]; tz = V0[it_, 2]; x0 = V0[it_, 0]
    def _prof(P_, z): m_ = (np.abs(P_[:, 0] - x0) < 0.0025) & (np.abs(P_[:, 2] - z) < 0.001); return np.percentile(P_[m_, 1], 5) if m_.sum() > 3 else -9
    qm = Q[(np.abs(Q[:, 0] - x0) < 0.004) & (np.abs(Q[:, 2] - tz) < 0.015)]; bl[1] = it_; Lf[1] = qm[np.argsort(qm[:, 1])[:20]].mean(0)
    zs = np.arange(tz - 0.008, tz - 0.026, -0.001); zq = zs[np.argmax([_prof(Q, z) for z in zs])]; zb = zs[np.argmax([_prof(V0[_mid], z) for z in zs])]
    cb = _mid[np.abs(V0[_mid, 2] - zb) < 0.0015]; bl[2] = cb[np.argmax(V0[cb, 1])]; Lf[2] = np.array([Lf[1][0], _prof(Q, zq), zq]); cf["lv"][[1, 2]] = True
    print("geometric nose pairs: tip", (V0[bl[1]] * 1000).round(0), "->", (Lf[1] * 1000).round(0), "subnasale", (V0[bl[2]] * 1000).round(0), "->", (Lf[2] * 1000).round(0))
lmk = np.array([k for k in KEY if bl[k] >= 0 and cf["lv"][k] and S[bl[k]]])
d, _ = tq.query(V0[ff]); print("rigid icp: base->cloud median mm", round(float(np.median(d)) * 1000, 2), "p90", round(float(np.percentile(d, 90)) * 1000, 2))
CAV = np.load('l1_fit/cavity_mask.npy') if os.path.exists('l1_fit/cavity_mask.npy') else np.zeros(n, bool); CAV = CAV | ((abs(Lap) > 0).astype(np.float32) @ CAV.astype(np.float32) > 0)  # nostril / mouth interiors (+1 ring): never fitted to depth
WSEM = float(os.environ.get('WSEM', 0.7))
SIL = np.load('l1_fit/silh_targets.npz') if '--silh' in sys.argv else None
HAIR = np.load('l1_fit/hair_v.npy') if '--hair' in sys.argv else np.zeros(n, bool)  # under-hair scalp is inferred, not scanned
sys.path.insert(0, 'gates'); import face_metrics as _fm; _mv = bl[_fm.MOUTH]; LIPR = cKDTree(V0[_mv[_mv >= 0]]).query(V0)[0] < 0.008
NOS = np.load('l1_fit/nostril_targets.npz') if '--nostrils' in sys.argv else None
LID = np.load('l1_fit/lid_targets.npz') if os.path.exists('l1_fit/lid_targets.npz') and '--lids' in sys.argv else None
X = V0.copy(); LtL = (Lap.T @ Lap).tocsr(); LV0 = Lap @ V0
sched = [(200, 0, 3, 0), (100, 0, 3, 0), (50, 0, 3, 0), (25, 0, 3, 0), (25, 1, 0, 0.008), (12, 1, 0, 0.006), (6, 1, 0, 0.005), (4, 1, 0, 0.005), (3, 1, 0, 0.005), (3, 1, 0, 0.005), (2, 1, 0, 0.004), (1.5, 1, 0, 0.004)]
sched = [q for q in sched if q[1] > 0 or q[0] >= float(os.environ.get('S1MIN', 0))]  # coarse landmark warp must stay smooth: single-vertex landmark pulls at low stiffness leave dents that the re-base then preserves
# cloud normals (PCA, unoriented) for normal-compatibility filtering
_, nbq = tq.query(Q, k=12); dqn = Q[nbq] - Q[nbq].mean(1, keepdims=True); QN = np.linalg.eigh(np.einsum("nki,nkj->nij", dqn, dqn))[1][:, :, 0]; del nbq, dqn
Fsk = F[FM == 0]; ADJ = (abs(Lap) > 0).astype(np.float32).tocsr()
def fnorm(Y):
    a = np.cross(Y[Fsk[:, 1]] - Y[Fsk[:, 0]], Y[Fsk[:, 2]] - Y[Fsk[:, 0]]); return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-15)
FN0 = fnorm(V0)
# lower nose: normal-compatible closest-point pull (lets the nostril rims slide to where the scan faces the same way)
QNo = QN * np.sign((np.array([0.0, -0.35, V0[bl[6], 2] - 0.04]) - Q) * QN).sum(1, keepdims=True)
_m = (np.abs(V0[:, 0]) < 0.004) & S & (V0[:, 2] > V0[bl[6], 2] - 0.06) & (V0[:, 2] < V0[bl[6], 2]); TIP0 = V0[np.where(_m)[0][np.argmin(V0[_m, 1])]]
NOSE = np.where(S & ~CAV & (np.linalg.norm(V0 - TIP0, axis=1) < 0.03) & (V0[:, 2] < TIP0[2] + 0.012))[0] if "--nosecp" in sys.argv else np.zeros(0, int); print("nose cp verts", len(NOSE), "tip", (TIP0 * 1000).round(0))
for it, (ws, wd, wl, dmax) in enumerate(sched):
    if wd > 0 and sched[it - 1][1] == 0:  # stage 2 starts: re-base the regulariser on the semantic coarse warp
        _W = sp.diags(1.0 / np.maximum(np.asarray(ADJ.sum(1)).ravel(), 1)) @ ADJ; _D = X - V0
        for _ in range(int(os.environ.get('S1SM', 0))): _D = np.where(S[:, None], _W @ _D, _D)  # keep the coarse warp, drop single-landmark dents
        X = V0 + _D
        LV0 = Lap @ X; FN0 = fnorm(X); print('re-based on coarse warp')
    Nn = vnormals(X)
    # normal-shooting correspondences: robust mean signed offset of cloud points inside a cylinder around the vertex normal
    cand = np.where(S & VIS & ~CAV & ~HAIR & (Nn[:, 1] < 0.3) & (N0[:, 2] > -0.5))[0] if wd > 0 else np.zeros(0, int); sd = np.zeros(n); data = np.zeros(n, bool); rad = 0.002
    nb = tq.query_ball_point(X[cand], dmax)
    for k, i in zip(cand, nb):
        if len(i) < 6: continue
        i = np.asarray(i); dq = Q[i] - X[k]; h = dq @ Nn[k]; perp = np.linalg.norm(dq - h[:, None] * Nn[k], axis=1); h = h[(perp < rad) & (np.abs(QN[i] @ Nn[k]) > 0.7)]
        if len(h) < 6: continue
        sd[k] = np.median(h); data[k] = True
    if NR.any() and data.any():  # lower nose: grazing-angle depth is noisy there -> denoise the offsets over the surface and trust them less
        for _ in range(int(os.environ.get('NOSESM', 0))):
            sm = (ADJ @ (sd * data)) / np.maximum(ADJ @ data.astype(np.float32), 1); sd = np.where(NR & data, sm, sd)
    for _ in range(int(os.environ.get('GSM', 0)) if data.any() else 0):  # sensor noise is ~0.3 mm per sample: average offsets over the 1-ring everywhere
        sd = np.where(data, (ADJ @ (sd * data)) / np.maximum(ADJ @ data.astype(np.float32), 1), sd)
    tgt = X + Nn * sd[:, None]
    wD = np.zeros(n); wD[data] = wd; wD[NR] *= float(os.environ.get('NOSEW', 1)); wD[LIPR] *= float(os.environ.get('LIPW', 1))  # lips: fine relief (vermilion roll) needs the scan to outweigh the template's smoothness
    wL = np.zeros(n); Tl = np.zeros((n, 3)); wL[bl[lmk]] = wl; Tl[bl[lmk]] = Lf[lmk]
    if "--sem" in sys.argv:  # dense semantic landmarks slide vertices tangentially; depth data fixes the normal direction
        la = np.array([k for k in inner if bl[k] >= 0 and cf["lv"][k] and S[bl[k]]]); vi = bl[la]; dd = Lf[la] - X[vi]
        if wd > 0: dd = dd - (dd * Nn[vi]).sum(1)[:, None] * Nn[vi]
        wL[vi] = max(wl, WSEM); Tl[vi] = X[vi] + dd
        if wl > 0: Tl[bl[lmk]] = Lf[lmk]
    if SIL is not None and wd > 0:  # far-cheek outline from the +-30 deg views (grazing surface the depth sensor cannot see)
        wL[SIL['idx']] += float(os.environ.get('SILW', 1.0)); Tl[SIL['idx']] = SIL['tgt']
    if NOS is not None:  # nostril rims slide onto the inferred under-shelf of the nose (coarse stage strong, fine stage weak)
        _w = float(os.environ.get('NOSW1', 1.0)) if wd == 0 else float(os.environ.get('NOSW2', 0.1))
        wL[NOS['idx']] += _w; Tl[NOS['idx']] = NOS['tgt']
    if LID is not None:
        wL[LID['idx']] = 10.0; Tl[LID['idx']] = LID['tgt']
        dl, _ = cKDTree(X[LID['idx']]).query(X); wD[dl < float(os.environ.get('LIDEX', 0.004))] = 0
    if wd > 0 and len(NOSE):
        dn, jn = tq.query(X[NOSE], k=40, distance_upper_bound=0.008); okn = np.isfinite(dn) & ((QNo[np.minimum(jn, len(Q) - 1)] * Nn[NOSE][:, None]).sum(-1) > 0.8)
        has = okn.any(1); first = okn.argmax(1); vn = NOSE[has]; tn = Q[jn[has, first[has]]]
        wL[vn] += 0.5; Tl[vn] = (Tl[vn] * (wL[vn] - 0.5)[:, None] + 0.5 * tn) / wL[vn][:, None]
    Xp = X
    for rnd in range(6):  # fold guard: release constraints around triangles that flip, then re-solve
        M = ws * LtL + sp.diags(wD + wL + 1e-4); rhs = ws * (Lap.T @ LV0) + wD[:, None] * tgt + wL[:, None] * Tl + 1e-4 * Xp
        solve = factorized(M.tocsc()); X = np.stack([solve(rhs[:, i]) for i in range(3)], 1)
        bad = (fnorm(X) * FN0).sum(1) < 0.2
        if bad.sum() == 0 or rnd == 5 or os.environ.get('FOLDGUARD', '0') == '0': break
        m = np.zeros(n, np.float32); m[np.unique(Fsk[bad])] = 1
        for _ in range(3): m = ((ADJ @ m) > 0).astype(np.float32)
        m = m > 0; wD[m] = 0; keepl = np.zeros(n, bool)
        if LID is not None: keepl[LID['idx']] = True
        wL[m & ~keepl] = 0
    print("   folds", int(bad.sum()), "rounds", rnd)
    d2 = np.abs(sd[data]) if data.any() else np.zeros(1); print(f"iter {it}: data verts {data.sum()} pre-solve median |res| mm {np.median(d2) * 1000:.2f} p90 {np.percentile(d2, 90) * 1000:.2f} max disp mm {np.linalg.norm(X - V0, axis=1).max() * 1000:.1f}")
# --- non-skin components follow nearby skin
disp = X - V0; ts_ = cKDTree(V0[S]); dS = disp[S]; Xn = V0 + 0
Xn[S] = X[S]
for c in range(ncomp):
    if c == skin_comp: continue
    vi = np.where(comp == c)[0]
    fm_c = FM[np.isin(F[:, 0], vi)]; mname = mats[np.bincount(fm_c).argmax()].lower() if len(fm_c) else ""
    if "eyes" in mname or "teeth" in mname:
        j = np.unique(np.concatenate([np.asarray(q, dtype=np.int64) for q in ts_.query_ball_point(V0[vi][::5], 0.012)]))
        if len(j) < 20: _, j = ts_.query(V0[vi].mean(0), k=200)
        Xn[vi] = V0[vi] + np.median(dS[j], 0)
        if "eyes" in mname and LID is not None:  # each eyeball rides its own eyelid opening, so it stays centred in the socket
            lp = [LID['idx'][i:i + 52] for i in range(0, len(LID['idx']), 52)]; k = int(np.argmin([np.linalg.norm(V0[q].mean(0) - V0[vi].mean(0)) for q in lp]))
            if np.linalg.norm(V0[lp[k]].mean(0) - V0[vi].mean(0)) < 0.02: Xn[vi] = V0[vi] + X[lp[k]].mean(0) - V0[lp[k]].mean(0)
    else:
        _, j = ts_.query(V0[vi], k=8); Xn[vi] = V0[vi] + dS[j].mean(1)
np.savez("l1_fit/fit.npz", V=Xn, V0=V0, data=data, lm_idx=bl, cav=CAV)
print("saved; mean disp mm face", round(float(np.linalg.norm(disp[data], axis=1).mean() * 1000), 2))
