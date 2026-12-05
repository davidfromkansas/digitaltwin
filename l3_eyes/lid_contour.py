"""Lid outline check, geometry only (no render): the mesh's visible lid edges (top and bottom of the visible eyeball in each image column, from a rasterised skin/eyeball label image at 4x) through the calibrated cameras vs the capture's lid landmarks, in frontal frames (|yaw| < 12 deg).
For each landmark on the upper / lower lid: vertical distance in the image between the landmark and the mesh edge at the same image x, converted to mm at the eye's depth.
Positive = mesh lid is higher in the image than the capture's. s = position along the eye from the x<0 corner (0) to the x>0 corner (1) of the mesh.
Writes <out>.json {eye: {upper|lower: {s: [...], err_mm: [...]}}, summary}. usage: lid_contour.py <V.npy|-> <out>"""
import cv2, numpy as np, json, sys, collections
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0, T, M = g['V'].astype(float), g['T'], g['M']; V = V0 if sys.argv[1] == '-' else np.load(sys.argv[1])
LM = [dict(c=(33, 133), upper=[246, 161, 160, 159, 158, 157, 173], lower=[7, 163, 144, 145, 153, 154, 155]), dict(c=(263, 362), upper=[466, 388, 387, 386, 385, 384, 398], lower=[249, 390, 373, 374, 380, 381, 382])]
ec = collections.Counter()
for tri in T[M == 0]:
    for i, j in ((0, 1), (1, 2), (2, 0)): p, q = int(tri[i]), int(tri[j]); ec[(min(p, q), max(p, q))] += 1
sk = np.unique(T[M == 0]); bv = sorted({v for e, c in ec.items() if c == 1 for v in e}); loops = {}; SC = {}; TS = T[M == 0]; TE = {'pos': T[M == 3], 'neg': T[M == 4]}
for s, m in (('pos', 3), ('neg', 4)):
    Pe = V0[np.unique(T[M == m])]; x = np.linalg.lstsq(np.c_[2 * Pe, np.ones(len(Pe))], (Pe ** 2).sum(1), rcond=None)[0]; SC[s] = (x[:3], np.sqrt(x[3] + x[:3] @ x[:3]))
    E = V0[np.unique(T[M == m])].mean(0); loops[s] = (E, [v for v in bv if abs(V0[v, 0] - E[0]) < .022 and abs(V0[v, 2] - E[2]) < .014 and V0[v, 1] < -.095])
ks = sorted((k for k, v in cm.VIEWS.items() if abs(v.get('yaw', 99)) < 12), key=int); ks = ks[::max(1, len(ks) // 10)]; acc = collections.defaultdict(list)
for k in ks:
    v = cm.VIEWS[k]; R, t = np.array(v['R']), np.array(v['t']); fx, fy, cx, cy = v['K']; P = detect_landmarks(cv2.imread(f"{cm.D}/video_{int(k):06d}.jpg"))
    if P is None: continue
    pr = lambda X: (lambda Xc: np.c_[Xc[:, 0] / Xc[:, 2] * fx + cx, Xc[:, 1] / Xc[:, 2] * fy + cy, Xc[:, 2]])((np.atleast_2d(X) - t) @ R)
    for s, (E, loop) in loops.items():
        e = pr(E)[0]; lm = min(LM, key=lambda q: np.linalg.norm(P[list(q['c'])].mean(0)[:2] - e[:2])); L = pr(V[loop]); L0 = V0[loop]; mmpp = e[2] / fx * 1000
        i0, i1 = np.argmin(L0[:, 0]), np.argmax(L0[:, 0]); sx = (L0[:, 0] - L0[i0, 0]) / (L0[i1, 0] - L0[i0, 0]); zl = L0[i0, 2] + (L0[i1, 2] - L0[i0, 2]) * sx
        o = np.argsort(L[:, 0]); x0, y0 = int(e[0]) - 70, int(e[1]) - 50; SS = 4; lab = np.zeros((100 * SS, 140 * SS), np.uint8); tt = np.r_[TS[np.abs(V0[TS[:, 0], 0] - E[0]) < .04], TE[s]]; lb = np.r_[np.ones(len(tt) - len(TE[s])), 2 * np.ones(len(TE[s]))]
        Pt = pr(V[tt.ravel()]).reshape(-1, 3, 3); zo = np.argsort(-Pt[:, :, 2].mean(1))                 # painter's order, far to near: 1 = skin, 2 = eyeball
        for q in zo: cv2.fillConvexPoly(lab, np.round((Pt[q, :, :2] - [x0, y0]) * SS * 8).astype(np.int32), int(lb[q]), shift=3)
        for part in ('upper', 'lower'):       # visible edge = top / bottom of the visible eyeball in the image column of the landmark
            for i in lm[part]:
                col = np.where(lab[:, int(np.clip((P[i][0] - x0) * SS, 0, lab.shape[1] - 1))] == 2)[0]
                if len(col) > 4 and L[:, 0].min() < P[i][0] < L[:, 0].max(): acc[s, part].append((float(np.interp(P[i][0], L[o, 0], sx[o])), float((P[i][1] - ((col[0] if part == 'upper' else col[-1] + 1) / SS + y0)) * mmpp)))
        cc = sorted(P[list(lm['c'])][:, 0]); acc[s, 'width'].append((0.0, float((cc[1] - cc[0] - (L[:, 0].max() - L[:, 0].min())) * mmpp)))
out = {}; worst = 0
for (s, part), a in acc.items():
    a = np.array(a)
    if part == 'width': out.setdefault(s, {})['width_err_mm'] = round(float(a[:, 1].mean()), 2); continue
    b = np.clip((a[:, 0] * 6).astype(int), 0, 5); ss = [round(float(a[b == i, 0].mean()), 3) for i in range(6) if (b == i).any()]; er = [round(float(np.median(a[b == i, 1])), 2) for i in range(6) if (b == i).any()]
    out.setdefault(s, {})[part] = dict(s=ss, err_mm=er); mid = [e for q, e in zip(ss, er) if 0.15 < q < 0.85]; worst = max(worst, max(abs(np.array(mid)))); print(s, part, 's', ss, 'err mm', er)
out['summary'] = dict(n_frames=len(ks), worst_mid_err_mm=round(float(worst), 2), widths={s: out[s].get('width_err_mm') for s in ('pos', 'neg')}); print(out['summary']); json.dump(out, open(sys.argv[2] + '.json', 'w'), indent=1)
