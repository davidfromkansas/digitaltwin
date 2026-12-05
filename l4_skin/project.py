"""Multi-view skin colour projection: capture RGB frames -> head UV texture, on the fit54 mesh through the calibrated capture cameras.
usage: project.py <out_prefix> [S=2048] [nviews=48]
Writes <prefix>_color.png (BGR), <prefix>_weight.npy (sum of blend weights), <prefix>_nviews.npy, <prefix>_std.npy (per-texel colour spread across views)."""
import sys, json, cv2, numpy as np
out = sys.argv[1]; S = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; NV = int(sys.argv[3]) if len(sys.argv) > 3 else 48
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"
d = np.load("l4_skin/head_uv.npz"); V, T, UV, M = d["V"], d["T"], d["UV"], d["M"]; W, H = 720, 1280
skin = M == 0; Ts, UVs = T[skin], UV[skin]
# vertex normals (all faces)
fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
for i in range(3): np.add.at(N, T[:, i], fn)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
# rasterise UV space: per-texel triangle id + barycentrics
tid = np.full((S, S), -1, np.int32); p = UVs.copy(); p[:, :, 1] = 1 - p[:, :, 1]; p *= S - 1
for i, q in enumerate(np.round(p * 8).astype(np.int32)): cv2.fillConvexPoly(tid, q, i, shift=3)
ys, xs = np.nonzero(tid >= 0); ti = tid[ys, xs]; a, b, c = p[ti, 0], p[ti, 1], p[ti, 2]; P = np.stack([xs, ys], 1).astype(float)
v0, v1, v2 = b - a, c - a, P - a; den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; den[np.abs(den) < 1e-9] = 1e-9
w1 = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den; w2 = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den; bw = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1); bw /= bw.sum(1, keepdims=True)
X = (V[Ts[ti]] * bw[:, :, None]).sum(1); Nx = (N[Ts[ti]] * bw[:, :, None]).sum(1); Nx /= np.linalg.norm(Nx, axis=1, keepdims=True) + 1e-12
np.savez_compressed("l4_skin/texel_geo_%d.npz" % S, ys=ys, xs=xs, X=X.astype(np.float32), N=Nx.astype(np.float32), ti=ti)
views = json.load(open("l1_fit/all_views.json")); ks = sorted(views, key=lambda k: views[k]["yaw"])
# pick NV views evenly spread over yaw, sharpest of each yaw bin
yaw = np.array([views[k]["yaw"] for k in ks]); bins = np.linspace(yaw.min(), yaw.max() + 1e-6, NV + 1); sel = []
for i in range(NV):
    cand = [k for k, y in zip(ks, yaw) if bins[i] <= y < bins[i + 1]][:12]
    if not cand: continue
    sh = [cv2.Laplacian(cv2.cvtColor(cv2.imread(f"{D}/video_{int(k):06d}.jpg")[300:1100, 100:620], cv2.COLOR_BGR2GRAY), cv2.CV_32F).var() for k in cand]
    sel.append(cand[int(np.argmax(sh))])
print("views", len(sel), [round(views[k]["yaw"]) for k in sel])
def zbuf(R, t, K):
    Xc = (V - t) @ R; fx, fy, cx, cy = K; z = Xc[:, 2]; uv = np.stack([Xc[:, 0] / z * fx + cx, Xc[:, 1] / z * fy + cy], 1)
    tz = z[T].mean(1); Z = np.zeros((H, W), np.float32); pts = np.round(uv[T] * 8).astype(np.int32)
    for i in np.argsort(-tz):
        if tz[i] > 0.05: cv2.fillConvexPoly(Z, pts[i], float(tz[i]), shift=3)
    return Z
n = len(X); SC = np.zeros((n, len(sel), 3), np.uint8); SW = np.zeros((n, len(sel)), np.float16); acc = np.zeros((n, 3)); acc2 = np.zeros((n, 3)); wsum = np.zeros(n); cnt = np.zeros(n, np.int32); best = np.zeros(n); bestc = np.zeros((n, 3))
for k in sel:
    v = views[k]; R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; im = cv2.imread(f"{D}/video_{int(k):06d}.jpg").astype(np.float32)
    Z = zbuf(R, t, v["K"]); Xc = (X - t) @ R; z = Xc[:, 2]; u = Xc[:, 0] / z * fx + cx; w_ = Xc[:, 1] / z * fy + cy
    vd = (t - X); vd /= np.linalg.norm(vd, axis=1, keepdims=True); cosv = (vd * Nx).sum(1)
    inb = (u > 2) & (u < W - 3) & (w_ > 2) & (w_ < H - 3) & (z > 0.05); ui = np.clip(np.round(u).astype(int), 0, W - 1); vi = np.clip(np.round(w_).astype(int), 0, H - 1)
    Zm = cv2.erode(np.where(Z > 0, Z, 9.0), np.ones((5, 5), np.uint8))  # nearest surface in a 5px window: rejects texels near an occluding edge
    vis = inb & (cosv > 0.25) & (z < Zm[vi, ui] + 0.004)
    uc = np.clip(u, 0, W - 1.001); vc = np.clip(w_, 0, H - 1.001); x0 = uc.astype(int); y0 = vc.astype(int); ax = (uc - x0)[:, None]; ay = (vc - y0)[:, None]
    col = (im[y0, x0] * (1 - ax) + im[y0, x0 + 1] * ax) * (1 - ay) + (im[y0 + 1, x0] * (1 - ax) + im[y0 + 1, x0 + 1] * ax) * ay
    w = np.where(vis, np.clip(cosv, 0, 1) ** 4, 0.0)
    j = sel.index(k); SC[:, j] = np.clip(col, 0, 255); SW[:, j] = w
    acc += col * w[:, None]; acc2 += col ** 2 * w[:, None]; wsum += w; cnt += vis; up = w > best; best[up] = w[up]; bestc[up] = col[up]
mean = acc / np.maximum(wsum, 1e-9)[:, None]; std = np.sqrt(np.maximum(acc2 / np.maximum(wsum, 1e-9)[:, None] - mean ** 2, 0)).mean(1)
def img(vals, dt=np.float32, ch=1):
    o = np.zeros((S, S, ch) if ch > 1 else (S, S), dt); o[ys, xs] = vals; return o
cv2.imwrite(out + "_color.png", np.clip(img(mean, np.float32, 3), 0, 255).astype(np.uint8)); cv2.imwrite(out + "_best.png", np.clip(img(bestc, np.float32, 3), 0, 255).astype(np.uint8))
np.save(out + "_weight.npy", img(wsum)); np.save(out + "_nviews.npy", img(cnt, np.int32)); np.save(out + "_std.npy", img(std))
cov = (wsum > 0.3).mean(); print("texels", n, "covered(w>0.3)", round(float(cov), 3), "median std", round(float(np.median(std[wsum > 0.3])), 2))
keep = cnt > 0; np.savez("l4_skin/stack_%d.npz" % S, idx=np.nonzero(keep)[0], C=SC[keep], W=SW[keep], yaw=np.array([views[k]["yaw"] for k in sel]), sel=np.array(sel))
