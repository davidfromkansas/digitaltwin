"""Hair outline check in capture pixels (same camera). Hair mask = dark, low-saturation pixels (V < 80 of 255) above the brow landmarks, largest connected blob, in both the
capture frame and the render (render background is transparent -> not hair). Reports per view: IoU of the two masks, hair area ratio render/capture, and the hairline height
at the face centre line (lowest hair pixel above the nose bridge) in both, as px and mm (1 px = PXMM mm at the face). The capture frame cuts the top of the hair off in most
views, so this checks the hairline and side outline, not the hair's height. usage: hair_checks.py <render_dir> [views...]"""
import cv2, numpy as np, sys, json
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm, face_metrics as fm
def mask(bgr, ytop, alpha=None):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV); m = (hsv[..., 2] < 80).astype(np.uint8)
    if alpha is not None: m &= (alpha > 128).astype(np.uint8)
    m[ytop:] = 0; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    return (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])) if n > 1 else m.astype(bool)
out = {}
for k in [int(x) for x in sys.argv[2:]] or [164, 288, 408, 440]:
    cap = cv2.imread(f"{cm.D}/video_{k:06d}.jpg"); r = cv2.imread(f'{sys.argv[1]}/view_{k}.png', cv2.IMREAD_UNCHANGED); r = cv2.resize(r, (cap.shape[1], cap.shape[0]), interpolation=cv2.INTER_AREA); P = fm.detect_landmarks(cap)
    ytop = int(P[fm.L_BROW + fm.R_BROW, 1].min() - 8); io = np.linalg.norm(P[33, :2] - P[263, :2]); pxmm = 92.0 / io      # outer eye corners are about 92 mm apart on the mesh
    A, B = mask(cap, ytop), mask(r[..., :3], ytop, r[..., 3]); xc = int(P[168, 0]); ca, cb = [np.nonzero(m[:, xc - 6:xc + 7].any(1))[0] for m in (A, B)]
    out[str(k)] = dict(iou=round(float((A & B).sum() / max((A | B).sum(), 1)), 2), area_ratio=round(float(B.sum() / max(A.sum(), 1)), 2), hairline_y_cap=int(ca.max()) if len(ca) else None, hairline_y_rend=int(cb.max()) if len(cb) else None,
                       hairline_diff_mm=round(float((cb.max() - ca.max()) * pxmm), 1) if len(ca) and len(cb) else None)
    v = cap.copy(); v[A & ~B] = (0, 0, 255); v[B & ~A] = (255, 128, 0); v[A & B] = (0, 200, 0); cv2.imwrite(f'{sys.argv[1]}/hairmask_{k}.jpg', np.hstack([cap, r[..., :3], v])[:int(P[1, 1])])
for k, v in out.items(): print(k, v)
json.dump(out, open(f'{sys.argv[1]}/hair_checks.json', 'w'), indent=1)
