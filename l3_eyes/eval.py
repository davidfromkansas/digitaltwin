"""L3 eye check: render vs capture from the same cameras (frontal views). Landmarks are detected in both images.
 1. iris colour relative to the cheek, render vs capture. Brightness is compared as the ratio iris/cheek in linear light (scaled so that a factor of 2 = 10 units),
    chroma as the a*, b* difference iris - cheek. A plain L* difference depends on the render's exposure; the ratio does not.
 2. iris diameter / eye width, and lid opening / iris diameter                              (shape of the visible eye)
 3. iris centre position between the eye corners                                             (gaze / eye placement)
 4. sclera colour relative to the cheek
Limits are provisional (mine). usage: eval.py <render_dir> <out_prefix>"""
import cv2, numpy as np, json, sys
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
rd, out = sys.argv[1:3]
def rel(px, ck_bgr):
    l1, l0 = cm.lab(np.median(px, 0))[0], cm.lab(ck_bgr)[0]; Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    return np.array([10 * np.log2(max(Y(l1[0]), 1e-4) / Y(l0[0])), l1[1] - l0[1], l1[2] - l0[2]])
def meas(im):
    P = detect_landmarks(im)
    if P is None: return None
    sc = im.shape[1] / 720; r = {}
    ck = (np.median(np.vstack([im[int(P[i][1] - 12 * sc):int(P[i][1] + 12 * sc), int(P[i][0] - 12 * sc):int(P[i][0] + 12 * sc)].reshape(-1, 3) for i in (205, 425)]).astype(np.float32), 0))
    yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]
    for side, c, ring, corners, lids in (('R', 468, (469, 470, 471, 472), (33, 133), (159, 145)), ('L', 473, (474, 475, 476, 477), (263, 362), (386, 374))):
        d = (np.linalg.norm(P[ring[0]] - P[ring[2]]) + np.linalg.norm(P[ring[1]] - P[ring[3]])) / 2; x, y = P[c]; rr = d / 2; dd = np.hypot(xx - x, yy - y)
        ann = (dd > 0.5 * rr) & (dd < 0.85 * rr) & (yy > P[lids[0]][1] + 0.15 * rr) & (yy < P[lids[1]][1] - 0.1 * rr); px = im[ann].astype(np.float32); g = px.mean(1)
        px = px[(g >= np.percentile(g, 15)) & (g <= np.percentile(g, 80))]
        # sclera: brightest third of the pixels inside the eye opening and outside the iris
        poly = np.array([P[i] for i in ((33, 160, 159, 158, 133, 153, 145, 144) if side == 'R' else (263, 387, 386, 385, 362, 380, 374, 373))], np.int32)
        m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [poly], 1); m = cv2.erode(m, np.ones((3, 3), np.uint8)).astype(bool) & (dd > 1.1 * rr); sp = im[m].astype(np.float32); sg = sp.mean(1)
        sp = sp[sg >= np.percentile(sg, 66)] if len(sp) > 10 else sp
        r[side] = {'iris_minus_cheek': rel(px, ck).round(1).tolist(), 'sclera_minus_cheek': rel(sp, ck).round(1).tolist() if len(sp) else None,
                   'iris_over_width': round(float(d / np.linalg.norm(P[corners[0]] - P[corners[1]])), 3), 'open_over_iris': round(float(np.linalg.norm(P[lids[0]] - P[lids[1]]) / d), 3),
                   'cx_rel': round(float((x - P[corners[0]][0]) / (P[corners[1]][0] - P[corners[0]][0])), 3), 'c': [float(x), float(y)], 'd': float(d)}
    return r
res = {'views': {}}; W = {'iris_dE': [], 'sclera_dE': [], 'iris_over_width_err_pct': [], 'open_over_iris_err_pct': [], 'cx_err': []}; tiles = []
for k in json.load(open('l3_eyes/views.json')):
    cap = cv2.imread(f"{cm.D}/video_{int(k):06d}.jpg"); r = cv2.imread(f"{rd}/view_{k}.png", cv2.IMREAD_UNCHANGED); a = r[:, :, 3:] / 255.0; ren = (r[:, :, :3] * a + 200 * (1 - a)).astype(np.uint8)
    mc, mr = meas(cap), meas(ren)
    if mc is None or mr is None: res['views'][k] = 'no face'; continue
    v = {}
    for s in 'RL':
        v[s] = {'iris_dE': round(float(np.linalg.norm(np.array(mc[s]['iris_minus_cheek']) - mr[s]['iris_minus_cheek'])), 1),
                'sclera_dE': round(float(np.linalg.norm(np.array(mc[s]['sclera_minus_cheek']) - mr[s]['sclera_minus_cheek'])), 1) if mc[s]['sclera_minus_cheek'] and mr[s]['sclera_minus_cheek'] else None,
                'iris_over_width_err_pct': round(abs(mr[s]['iris_over_width'] / mc[s]['iris_over_width'] - 1) * 100, 1), 'open_over_iris_err_pct': round(abs(mr[s]['open_over_iris'] / mc[s]['open_over_iris'] - 1) * 100, 1),
                'cx_err': round(abs(mr[s]['cx_rel'] - mc[s]['cx_rel']), 3), 'capture': {q: mc[s][q] for q in ('iris_minus_cheek', 'sclera_minus_cheek', 'iris_over_width', 'open_over_iris', 'cx_rel')},
                'render': {q: mr[s][q] for q in ('iris_minus_cheek', 'sclera_minus_cheek', 'iris_over_width', 'open_over_iris', 'cx_rel')}}
        for q in W:
            if v[s][q] is not None: W[q].append(v[s][q])
        x, y = mc[s]['c']; f = ren.shape[1] / 720; x2, y2 = mr[s]['c']
        tiles.append(np.hstack([cv2.resize(cap[int(y - 45):int(y + 45), int(x - 75):int(x + 75)], (600, 360), interpolation=cv2.INTER_CUBIC), cv2.resize(ren[int(y2 - 45 * f):int(y2 + 45 * f), int(x2 - 75 * f):int(x2 + 75 * f)], (600, 360), interpolation=cv2.INTER_AREA)]))
    res['views'][k] = v
for q in W: res[q + '_worst'] = max(W[q]) if W[q] else None
res['checks'] = {'iris_dE<=8': res['iris_dE_worst'] is not None and res['iris_dE_worst'] <= 8, 'sclera_dE<=12': res['sclera_dE_worst'] is not None and res['sclera_dE_worst'] <= 12,
                 'iris/width within 8%': res['iris_over_width_err_pct_worst'] is not None and res['iris_over_width_err_pct_worst'] <= 8,
                 'opening/iris within 15%': res['open_over_iris_err_pct_worst'] is not None and res['open_over_iris_err_pct_worst'] <= 15, 'iris centre within 0.06': res['cx_err_worst'] is not None and res['cx_err_worst'] <= 0.06}
res['pass'] = all(res['checks'].values()); json.dump(res, open(out + '_eval.json', 'w'), indent=1)
if tiles: cv2.imwrite(out + '_eyes.jpg', np.vstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 90])
for k, v in res['views'].items(): print(k, json.dumps(v))
print({k: v for k, v in res.items() if k != 'views'})
