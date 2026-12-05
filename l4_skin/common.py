"""Shared: head mesh, per-texel geometry, and sampling a capture frame at every skin texel through its calibrated camera."""
import json, cv2, numpy as np
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"; W, H = 720, 1280
_d = np.load("l4_skin/head_uv.npz"); V, T = _d["V"], _d["T"]; VIEWS = json.load(open("l1_fit/all_views.json"))
def geo(S=2048): return np.load("l4_skin/texel_geo_%d.npz" % S)
def sh_basis(N):
    x, y, z = N.T; return np.stack([np.ones(len(N)), x, y, z, x * y, y * z, x * z, x * x - y * y, 3 * z * z - 1], 1).astype(np.float32)
def zbuf(R, t, K):
    Xc = (V - t) @ R; fx, fy, cx, cy = K; z = Xc[:, 2]; uv = np.stack([Xc[:, 0] / z * fx + cx, Xc[:, 1] / z * fy + cy], 1)
    tz = z[T].mean(1); Z = np.zeros((H, W), np.float32); pts = np.round(uv[T] * 8).astype(np.int32)
    for i in np.argsort(-tz):
        if tz[i] > 0.05: cv2.fillConvexPoly(Z, pts[i], float(tz[i]), shift=3)
    return Z
def sample(k, X, N, im=None):
    """-> colour (n,3) float BGR, weight (n,) = cos^4 facing where visible else 0"""
    v = VIEWS[str(k)]; R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]
    if im is None: im = cv2.imread(f"{D}/video_{int(k):06d}.jpg")
    im = im.astype(np.float32); Z = zbuf(R, t, v["K"]); Xc = (X - t) @ R; z = Xc[:, 2]; u = Xc[:, 0] / z * fx + cx; w_ = Xc[:, 1] / z * fy + cy
    vd = t - X; vd /= np.linalg.norm(vd, axis=1, keepdims=True); cosv = (vd * N).sum(1)
    inb = (u > 2) & (u < W - 3) & (w_ > 2) & (w_ < H - 3) & (z > 0.05); ui = np.clip(np.round(u).astype(int), 0, W - 1); vi = np.clip(np.round(w_).astype(int), 0, H - 1)
    Zm = cv2.erode(np.where(Z > 0, Z, 9.0), np.ones((5, 5), np.uint8)); vis = inb & (cosv > 0.25) & (z < Zm[vi, ui] + 0.004)
    uc = np.clip(u, 0, W - 1.001); vc = np.clip(w_, 0, H - 1.001); x0 = uc.astype(int); y0 = vc.astype(int); ax = (uc - x0)[:, None]; ay = (vc - y0)[:, None]
    col = (im[y0, x0] * (1 - ax) + im[y0, x0 + 1] * ax) * (1 - ay) + (im[y0 + 1, x0] * (1 - ax) + im[y0 + 1, x0 + 1] * ax) * ay
    return col, np.where(vis, np.clip(cosv, 0, 1) ** 4, 0.0)
def fit_light(ratio, B, w0=None):
    """robust SH lighting fit of ratio = capture/albedo (one channel)"""
    w = np.ones(len(ratio), np.float32)
    for _ in range(4):
        co = np.linalg.lstsq(B * w[:, None], ratio * w, rcond=None)[0]; e = ratio - B @ co; sg = 1.4826 * np.median(np.abs(e)) + 1e-4; w = 1 / (1 + (e / (2 * sg)) ** 2)
    return co
def lab(bgr): return cv2.cvtColor(np.atleast_2d(bgr)[None].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[0].astype(float)
def refl(k, X, N):
    """mirror direction of the camera ray at each texel (head space): where skin shine comes from"""
    t = np.array(VIEWS[str(k)]["t"]); v = t - X; v /= np.linalg.norm(v, axis=1, keepdims=True); return 2 * (v * N).sum(1, keepdims=True) * N - v
def fit_light2(col, alb, Bn, Br, use_shine=True):
    """capture = albedo * diffuse(normal) [per channel, SH2] + shine(mirror dir) [white, SH2 without its constant term, shifted so its minimum is 0:
    a constant white offset cannot be told apart from diffuse light, so it is not allowed into the shine]. Robust linear fit per frame.
    -> (cd (9,3), cs (9,) with cs[0] = the shift)"""
    n = len(col); col = col.astype(np.float64); alb = np.maximum(alb.astype(np.float64), 1); Bn = Bn.astype(np.float64); Br = Br.astype(np.float64); cs = np.zeros(9)
    def diffuse(y):
        cd = np.zeros((Bn.shape[1], 3))
        for c in range(3):
            r = y[:, c] / alb[:, c]; w = np.ones(n)
            for _ in range(3):
                co = np.linalg.lstsq(Bn * w[:, None], r * w, rcond=None)[0]; e = r - Bn @ co; sg = 1.4826 * np.median(np.abs(e)) + 1e-4; w = 1 / (1 + (e / (2 * sg)) ** 2)
            cd[:, c] = co
        return cd
    cd = diffuse(col)
    if not use_shine: return cd, cs
    for _ in range(2):
        e = col - alb * (Bn @ cd); em = e.min(1)  # white excess = what all three channels have in common above the diffuse prediction
        w = np.ones(n)
        for _ in range(3):
            c1 = np.linalg.lstsq(Br[:, 1:] * w[:, None], em * w, rcond=None)[0]; r = em - Br[:, 1:] @ c1; sg = 1.4826 * np.median(np.abs(r)) + 1e-3; w = 1 / (1 + (r / (2.5 * sg)) ** 2)
        sh = Br[:, 1:] @ c1; cs = np.concatenate([[-np.percentile(sh, 2)], c1]); cd = diffuse(col - np.clip(Br @ cs, 0, 120)[:, None])
    return cd, cs
def shade2(cd, cs, Bn, Br): return np.clip(Bn @ cd, 0.2, 3.5), np.clip(Br @ cs, 0, 120)[:, None]
