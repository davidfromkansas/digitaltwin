"""Eye checks measured in pixels of BOTH images (replaces eval2.py's model-derived iris centre / diameter, which never read the render).
Per eye, inside the capture's eye box (0.5 eye widths either side of the corner midpoint, 0.25 up/down): pixels darker than THR x cheek luminance (blur 1.5 px) = iris + pupil + lash band.
 - dark centroid offset between capture and render, in eye widths          (iris / lid placement)
 - dark area ratio render / capture                                         (how much dark shows: opening size, iris size, lash weight)
 - mean |luminance term| difference in the box, 10*log2 units as in eval2  (structure of the opening, no colour, so the skin's known colour offset does not enter)
The face landmarks are used only to place the box, identically in both images. usage: pix_checks.py <render_dir> [thr=0.45]"""
import cv2, numpy as np, sys, json
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
THR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45; VJ = json.load(open('l3_eyes/views.json')); out = {}; W = {'cen': [], 'area': [], 'lum': []}
for k, v in VJ.items():
    cap = cv2.imread(f"{cm.D}/video_{int(k):06d}.jpg"); r = cv2.imread(f'{sys.argv[1]}/view_{k}.png', cv2.IMREAD_UNCHANGED); a = r[:, :, 3:] / 255.0
    ren = cv2.resize((r[:, :, :3] * a + 200 * (1 - a)).astype(np.uint8), (720, 1280), interpolation=cv2.INTER_AREA); P = detect_landmarks(cap); yy, xx = np.mgrid[:1280, :720]; Y = []
    for im in (cap, ren):
        g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.5) + 1; ck = np.median(np.hstack([g[int(P[i][1] - 12):int(P[i][1] + 12), int(P[i][0] - 12):int(P[i][0] + 12)].ravel() for i in (205, 425)])); Y.append(g / ck)
    for side, corners in (('R', (33, 133)), ('L', (263, 362))):
        c = P[list(corners)]; ew = np.linalg.norm(c[0] - c[1]); cx, cy = c[:, 0].mean(), c[:, 1].mean(); box = (np.abs(xx - cx) < 0.5 * ew) & (np.abs(yy - cy) < 0.25 * ew); dk = [box & (y < THR) for y in Y]
        if min(d.sum() for d in dk) < 20: continue
        cen = [np.array([xx[d].mean(), yy[d].mean()]) for d in dk]; o = dict(ew=round(float(ew), 1), cen_dx=round(float((cen[1] - cen[0])[0] / ew), 3), cen_dy=round(float((cen[1] - cen[0])[1] / ew), 3), area_ratio=round(float(dk[1].sum() / dk[0].sum()), 2), lum=round(float(np.abs(10 * np.log2(Y[1][box] / Y[0][box])).mean()), 1))
        out[f'{k}{side}'] = o; print(k, round(v.get('yaw', 0)), side, o)
        if ew > 60: W['cen'].append(np.hypot(o['cen_dx'], o['cen_dy'])); W['area'].append(o['area_ratio']); W['lum'].append(o['lum'])      # eyes seen wide enough to measure (far eye of a turned view dropped)
print(json.dumps({'n_eyes': len(W['cen']), 'centroid_off_worst': round(float(max(W['cen'])), 3), 'centroid_off_mean': round(float(np.mean(W['cen'])), 3), 'area_ratio_range': [min(W['area']), max(W['area'])], 'lum_mean': round(float(np.mean(W['lum'])), 1), 'lum_worst': max(W['lum'])}))
