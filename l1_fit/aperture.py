"""Visible eye-aperture sub-check: segments the eye opening in the video frame (non-skin pixels between the lids) and in the
calibrated clay render (eyeball pixels), compares height/width in pixels. usage: python l1_fit/aperture.py fitNN [fitMM ...]"""
import cv2, numpy as np, sys, json, os
sys.path.insert(0, "gates"); import face_metrics as fm
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames/"
def comp(mask, c):  # connected component nearest the eye centre
    n, lab, st, cen = cv2.connectedComponentsWithStats(mask.astype(np.uint8)); best = None
    for i in range(1, n):
        if st[i, 4] < 60: continue
        d = np.linalg.norm(cen[i] - c)
        if best is None or d < best[0]: best = (d, i)
    return (lab == best[1]) if best else np.zeros_like(mask)
def fill(m):  # close specular-highlight holes inside the opening
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); o = np.zeros(m.shape, np.uint8); cv2.drawContours(o, cs, -1, 1, -1); return o > 0
def hw(m):
    ys, xs = np.where(m)
    if len(xs) == 0: return 0.0, 0.0
    cols = m.sum(0); hh = float(np.percentile(cols[cols > 0], 90)); k = np.where(cols >= 0.2 * hh)[0]  # width where the opening is at least 20% of its height: drops lash/shadow tails at the corners, same rule for video and mesh
    EXT.append((int(k.min()), int(k.max()))); return hh, float(k.max() - k.min() + 1)
_sm = {}
def skinmask(T, f):
    if (T, f) not in _sm:
        b = np.load("l1_fit/base.npz"); Fs = b["F"][b["FM"] == 0]; V = np.load(f"l1_fit/{T}.npz")["V"]; v = json.load(open("l1_fit/all_views.json"))[str(f)]
        R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; Xc = (V - t) @ R; uv = np.stack([Xc[:, 0] / Xc[:, 2] * fx + cx, Xc[:, 1] / Xc[:, 2] * fy + cy], 1); m = np.zeros((1280, 720), np.uint8)
        zf = Xc[:, 2][Fs].mean(1); near = zf < Xc[np.load("l1_fit/lid_targets.npz")["idx"], 2].mean() + 0.012  # front of the head only: the back of the skull must not fill the opening
        for tri in np.round(uv[Fs[near]] * 8).astype(np.int32): cv2.fillConvexPoly(m, tri, 1, shift=3)
        _sm[(T, f)] = m > 0
    return _sm[(T, f)]
def loopmask(T, f, e):
    """Width uses the projected lid-margin vertex loop (pure geometry): colour thresholds on the clay render lose the grey
    socket gap at the corners or pick up shadow tails, which moved the measured width by +-10%. Height and IoU still use the render."""
    L = np.load("l1_fit/lid_targets.npz")["idx"]; V = np.load(f"l1_fit/{T}.npz")["V"]; v = json.load(open("l1_fit/all_views.json"))[str(f)]
    R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; i = 0 if e == "L" else 52; Xc = (V[L[i:i + 52]] - t) @ R
    u = np.stack([Xc[:, 0] / Xc[:, 2] * fx + cx, Xc[:, 1] / Xc[:, 2] * fy + cy], 1); u = u[np.argsort(np.arctan2(u[:, 1] - u[:, 1].mean(), u[:, 0] - u[:, 0].mean()))]
    m = np.zeros((1280, 720), np.uint8); cv2.fillPoly(m, [np.round(u).astype(np.int32)], 1); return m > 0
out = {}; tiles = []; EXT = []
for f, name in ((66, "front"),):
    ph = cv2.imread(f"{D}video_{f:06d}.jpg"); a = fm.detect_landmarks(ph); lab = cv2.cvtColor(ph, cv2.COLOR_BGR2LAB).astype(float)
    row = []
    for e, (i0, i1) in (("L", (33, 133)), ("R", (362, 263))):
        c = (a[i0] + a[i1]) / 2; w = np.linalg.norm(a[i1] - a[i0]); x0, x1, y0, y1 = int(c[0] - 0.75 * w), int(c[0] + 0.75 * w), int(c[1] - 0.45 * w), int(c[1] + 0.45 * w)
        sk = lab[y1 + 5:y1 + 25, x0:x1].reshape(-1, 3); sk = np.median(sk, 0); p = lab[y0:y1, x0:x1]
        m = fill(comp((p[:, :, 1] < sk[1] - 7) | (p[:, :, 0] < sk[0] * 0.55), c - [x0, y0])); h, wd = hw(m); out[f"video_{e}"] = dict(h=h, w=wd, ratio=round(h / max(wd, 1), 3))
        vis = ph[y0:y1, x0:x1].copy(); vis[m] = (0.5 * vis[m] + [0, 127, 0]).astype(np.uint8); cells = [vis]
        for T in sys.argv[1:]:
            cl = cv2.imread(f"gates/out_take6/m2_{T}/_m2_clay_{name}.png"); q = cl[y0:y1, x0:x1].astype(int); hsv = cv2.cvtColor(cl[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
            m2 = fill(comp((hsv[:, :, 1] > 90) | (q.sum(2) < 260), c - [x0, y0])); h2, _ = hw(m2); EXT.pop(); _, w2 = hw(loopmask(T, f, e)[y0:y1, x0:x1]); k_ = EXT.pop(); EXT.append((k_[0], k_[1])); out[f"{T}_{e}"] = dict(h=h2, w=w2, ratio=round(h2 / max(w2, 1), 3), h_err_pct=round(100 * (h2 - h) / h, 1), w_err_pct=round(100 * (w2 - wd) / wd, 1), iou=round(float((m & m2).sum() / max((m | m2).sum(), 1)), 3))
            v2 = cl[y0:y1, x0:x1].copy(); v2[m2] = (0.5 * v2[m2] + [0, 0, 127]).astype(np.uint8); cells.append(v2)
        row.append(np.hstack([cv2.resize(x, (240, 144)) for x in cells]))
    tiles.append(np.vstack(row))
json.dump(EXT, open("l1_fit/aperture_ext.json", "w")); cv2.imwrite("l1_fit/aperture.jpg", np.vstack(tiles)); print(json.dumps(out, indent=0))
