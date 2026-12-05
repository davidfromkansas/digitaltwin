"""L3 eye check v2: render vs capture through the same cameras. Landmarks are detected in the CAPTURE only and the same pixel positions are read in the render
(the first version detected landmarks in the render too, which is unreliable on a synthetic face). Colours are relative to the cheek patch of the same image:
brightness as 10*log2 of the linear-light ratio, chroma as the a*, b* difference.
 1. iris colour, 2. sclera colour (brightest third of the opening outside the iris)
 3. eye-box difference: mean colour difference over the box around each eye, both images blurred by 2 px (catches lid shadow, lash line, amount of white showing)
 4. iris centre: the mesh eyeball's iris centre (gaze fitted per view on the near eye, l3_eyes/fit_gaze.py) projected into the view vs the capture's iris landmark, as a fraction of
    eye width. Zero by construction for the near eye; for the other eye it tests eye spacing and convergence. Frontal views only (the far eye's landmark is unreliable at a turned head)
 5. iris diameter: the map's iris (11.8 mm) projected at the eye's depth vs the capture's iris landmark diameter. Frontal views only (the landmark ring is foreshortened when turned)
Limits are provisional (mine). usage: eval2.py <render_dir> <out_prefix> [look_view=408]"""
import cv2, numpy as np, json, sys, os, glob
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
rd, out = sys.argv[1:3]; look = sys.argv[3] if len(sys.argv) > 3 else '408'; VJ = json.load(open('l3_eyes/views.json')); g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'], g['T'], g['M']
def relimg(im, ck):   # per-pixel (10*log2 Y ratio, a - a_cheek, b - b_cheek)
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2Lab); c = cm.lab(ck)[0]; Y = lambda L: np.where(L > 8, ((L + 16) / 116) ** 3, L / 903.3)
    return np.dstack([10 * np.log2(np.maximum(Y(lab[..., 0]), 1e-3) / Y(c[0])), lab[..., 1] - c[1], lab[..., 2] - c[2]])
def eyes3d():
    r = {}
    for s, m in (('R', 3), ('L', 4)):
        P = V[np.unique(T[M == m])].astype(float); A = np.c_[2 * P, np.ones(len(P))]; x = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]; c = x[:3]; rad = np.sqrt(x[3] + c @ c)
        r[s] = (c, rad)
    return r
E3 = eyes3d(); GZ = json.load(open('l3_eyes/gaze.json')); res = {'views': {}}; W = {q: [] for q in ('iris_dE', 'sclera_dE', 'box_dE', 'centre_err', 'diam_err_pct')}; tiles = []
for f in sorted(glob.glob(rd + '/view_*.png')):
    k = os.path.basename(f)[5:-4]; cap = cv2.imread(f"{cm.D}/video_{int(k):06d}.jpg"); r = cv2.imread(f, cv2.IMREAD_UNCHANGED); a = r[:, :, 3:] / 255.0
    ren = cv2.resize((r[:, :, :3] * a + 200 * (1 - a)).astype(np.uint8), (720, 1280), interpolation=cv2.INTER_AREA); P = detect_landmarks(cap); v = VJ[k]; R, t = np.array(v['R']), np.array(v['t']); fx, fy, cx, cy = v['K']
    yy, xx = np.mgrid[:1280, :720]; rel = []
    for im in (cap, ren):
        ck = np.median(np.vstack([im[int(P[i][1] - 12):int(P[i][1] + 12), int(P[i][0] - 12):int(P[i][0] + 12)].reshape(-1, 3) for i in (205, 425)]).astype(np.float32), 0); rel.append(relimg(cv2.GaussianBlur(im, (0, 0), 2), ck))
    o = {}
    for side, c, ring, corners, lids, poly in (('R', 468, (469, 470, 471, 472), (33, 133), (159, 145), (33, 160, 159, 158, 133, 153, 145, 144)), ('L', 473, (474, 475, 476, 477), (263, 362), (386, 374), (263, 387, 386, 385, 362, 380, 374, 373))):
        # which mesh eye is this? the one whose projection is nearest the landmark
        d = (np.linalg.norm(P[ring[0]] - P[ring[2]]) + np.linalg.norm(P[ring[1]] - P[ring[3]])) / 2; x, y = P[c]; ew = np.linalg.norm(P[corners[0]] - P[corners[1]]); best = None
        for s3, (c3, rad) in E3.items():
            Xc = (c3 + rad * np.array(GZ[k]['pos' if c3[0] > 0 else 'neg']) - t) @ R; pr = np.array([Xc[0] / Xc[2] * fx + cx, Xc[1] / Xc[2] * fy + cy]); e = np.linalg.norm(pr - [x, y])
            if best is None or e < best[0]: best = (e, 11.8e-3 / Xc[2] * fx)
        dd = np.hypot(xx - x, yy - y); ann = (dd > 0.25 * d) & (dd < 0.42 * d) & (yy > P[lids[0]][1] + 0.08 * d) & (yy < P[lids[1]][1] - 0.05 * d)
        m = np.zeros((1280, 720), np.uint8); cv2.fillPoly(m, [np.array([P[i] for i in poly], np.int32)], 1); m = cv2.erode(m, np.ones((3, 3), np.uint8)).astype(bool) & (dd > 0.55 * d)
        box = (np.abs(xx - P[list(corners)][:, 0].mean()) < 0.65 * ew) & (np.abs(yy - P[list(corners)][:, 1].mean()) < 0.32 * ew); q = {}
        for nm, im_ in zip(('capture', 'render'), rel):
            sp = im_[m]; q[nm] = {'iris': np.median(im_[ann], 0).round(1).tolist() if ann.sum() > 20 else None, 'sclera': np.median(sp[sp[:, 0] >= np.percentile(sp[:, 0], 66)], 0).round(1).tolist() if len(sp) > 10 else None}
        de = lambda n: round(float(np.linalg.norm(np.array(q['capture'][n]) - q['render'][n])), 1) if q['capture'][n] and q['render'][n] else None
        o[side] = dict(q, iris_dE=de('iris'), sclera_dE=de('sclera'), box_dE=round(float(np.linalg.norm(rel[0][box] - rel[1][box], axis=1).mean()), 1), centre_err=round(float(best[0] / ew), 3), diam_err_pct=round(float(abs(best[1] / d - 1) * 100), 1))
        for n in W:
            if o[side][n] is not None and (abs(v.get('yaw', 0)) < 10 or n not in ('centre_err', 'diam_err_pct')): W[n].append(o[side][n])
    res['views'][k] = o; c = P[[33, 133, 362, 263]].mean(0).astype(int); w = int(np.ptp(P[[33, 263], 0]) * 0.75)
    for im in (cap, ren): tiles.append(cv2.resize(im[c[1] - w // 3:c[1] + w // 3, max(c[0] - w, 0):c[0] + w], (960, 320), interpolation=cv2.INTER_CUBIC))
for n in W: res[n + '_worst'] = max(W[n]); res[n + '_mean'] = round(float(np.mean(W[n])), 2)
res['checks'] = {'iris_dE<=8': res['iris_dE_worst'] <= 8, 'sclera_dE<=12': res['sclera_dE_worst'] <= 12, 'box_dE mean<=8': res['box_dE_mean'] <= 8, 'iris centre within 0.06 eye widths': res['centre_err_worst'] <= 0.06, 'iris diameter within 8%': res['diam_err_pct_worst'] <= 8}
res['pass'] = all(res['checks'].values()); json.dump(res, open(out + '_eval.json', 'w'), indent=1); cv2.imwrite(out + '_eyes.jpg', np.vstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 92])
for k, v in res['views'].items():
    for s in v: print(k, s, json.dumps(v[s]))
print({k: v for k, v in res.items() if k != 'views'})
