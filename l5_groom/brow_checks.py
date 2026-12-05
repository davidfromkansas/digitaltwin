"""Brow check measured in pixels of capture and render (same camera). The landmark brow NME in the gate barely reacts to brow hair (a bald-browed render scores the same),
so this compares the brow's dark band itself. Both images get the same filter as brows.py (luminance / its vertical closing over 13 mm -> darkness), inside the same box per brow
(from the capture's brow landmarks, padded). Per brow: band mask = darkness > 0.10; reports IoU of masks, centroid offset (px and % of inter-eye distance), length and thickness
ratio render/capture, and mean darkness inside the capture's mask for both. usage: brow_checks.py <render_dir> [views...]"""
import cv2, numpy as np, sys, json
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm, face_metrics as fm
def dk(bgr):
    Y = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.0) + 1
    return 1 - Y / cv2.GaussianBlur(cv2.morphologyEx(Y, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (1, 41))), (0, 0), 4)
out = {}
for k in [int(x) for x in sys.argv[2:]] or [164, 288, 408, 440]:
    cap = cv2.imread(f"{cm.D}/video_{k:06d}.jpg"); r = cv2.imread(f'{sys.argv[1]}/view_{k}.png'); r = cv2.resize(r, (cap.shape[1], cap.shape[0]), interpolation=cv2.INTER_AREA); P = fm.detect_landmarks(cap); io = np.linalg.norm(P[33, :2] - P[263, :2]); A, B = dk(cap), dk(r)
    for nm, idx, eye in (('R', fm.L_BROW, [33, 133, 159]), ('L', fm.R_BROW, [263, 362, 386])):
        p = P[idx, :2]; x0, x1 = int(p[:, 0].min() - 0.12 * io), int(p[:, 0].max() + 0.12 * io); y0 = int(p[:, 1].min() - 0.12 * io); y1 = int(min(p[:, 1].max() + 0.10 * io, P[eye, 1].min() - 0.06 * io)); x0 = max(x0, 0); x1 = min(x1, cap.shape[1] - 1)
        if x1 - x0 < 0.35 * io: continue       # far brow of a turned view: too foreshortened
        a, b = A[y0:y1, x0:x1], B[y0:y1, x0:x1]; ma, mb = a > 0.10, b > 0.10
        if ma.sum() < 50: continue
        def st(m):
            ys, xs = np.nonzero(m); return np.array([xs.mean(), ys.mean()]), np.subtract(*np.percentile(xs, [98, 2])), m.sum(0)[m.sum(0) > 0].mean()
        (ca, la, ta) = st(ma); (cb, lb, tb) = st(mb) if mb.sum() > 20 else (ca * np.nan, 0, 0)
        out[f'{k}{nm}'] = dict(iou=round(float((ma & mb).sum() / (ma | mb).sum()), 2), cen_off_px=[round(float(v), 1) for v in cb - ca], cen_off_pct=round(float(np.linalg.norm(cb - ca) / io * 100), 1), len_ratio=round(float(lb / la), 2), thick_ratio=round(float(tb / ta), 2), dark_cap=round(float(a[ma].mean()), 3), dark_rend=round(float(b[ma].mean()), 3))
for k, v in out.items(): print(k, v)
json.dump(out, open(f'{sys.argv[1]}/brow_checks.json', 'w'), indent=1)
