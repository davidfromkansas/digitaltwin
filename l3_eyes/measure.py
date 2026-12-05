"""David's iris from the capture: diameter (mm), centre position in the eye opening, colour. Frontal frames only. Writes l3_eyes/iris_ref.json + a crop sheet."""
import cv2, numpy as np, json, sys
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
A = json.load(open('l1_fit/all_views.json')); g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M, mats = g['V'], g['T'], g['M'], list(g['mats'])
print(mats)
ks = sorted([k for k in A if abs(A[k]['yaw']) < 6], key=lambda k: abs(A[k]['yaw']))[:12]
rows, crops = [], []
for k in ks:
    im = cv2.imread(f"{cm.D}/video_{int(k):06d}.jpg"); P = detect_landmarks(im)
    if P is None: continue
    R, t, K = np.array(A[k]['R']), np.array(A[k]['t']), A[k]['K']
    r = {'k': k, 'yaw': round(A[k]['yaw'], 1)}
    for side, c, ring, corners, lids in (('R', 468, (469, 470, 471, 472), (33, 133), (159, 145)), ('L', 473, (474, 475, 476, 477), (263, 362), (386, 374))):
        d_px = (np.linalg.norm(P[ring[0]] - P[ring[2]]) + np.linalg.norm(P[ring[1]] - P[ring[3]])) / 2
        x, y = P[c]; rr = d_px / 2
        yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]; dd = np.hypot(xx - x, yy - y)
        ann = (dd > 0.5 * rr) & (dd < 0.85 * rr) & (yy > P[lids[0]][1] + 0.15 * rr) & (yy < P[lids[1]][1] - 0.1 * rr)
        px = im[ann].astype(np.float32); g_ = px.mean(1); px = px[(g_ > np.percentile(g_, 15)) & (g_ < np.percentile(g_, 80))]
        scl = px.reshape(-1, 3)
        sm = (dd > 1.25 * rr) & (dd < 1.9 * rr) & (np.abs(yy - y) < 0.35 * rr); spx = im[sm].astype(np.float32); sg = spx.mean(1); spx = spx[sg > np.percentile(sg, 50)]
        r[side] = {'d_px': round(float(d_px), 2), 'eye_w_px': round(float(np.linalg.norm(P[corners[0]] - P[corners[1]])), 2), 'open_px': round(float(np.linalg.norm(P[lids[0]] - P[lids[1]])), 2),
                   'iris_lab': [round(float(v), 1) for v in cm.lab(np.median(scl, 0))[0]], 'sclera_lab': [round(float(v), 1) for v in cm.lab(np.median(spx, 0))[0]],
                   'cx_rel': round(float((x - P[corners[0]][0]) / (P[corners[1]][0] - P[corners[0]][0])), 3)}
        if len(crops) < 6: crops.append(cv2.resize(im[int(y - 60):int(y + 60), int(x - 100):int(x + 100)], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
    r['f'] = K[0]; rows.append(r); print(r)
json.dump(rows, open('l3_eyes/iris_raw.json', 'w'), indent=1)
cv2.imwrite('l3_eyes/_crops.jpg', np.vstack([np.hstack(crops[i:i + 2]) for i in range(0, len(crops) - 1, 2)]))
