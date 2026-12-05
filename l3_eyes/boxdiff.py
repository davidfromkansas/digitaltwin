"""Where the eye-area difference comes from. Same quantities as eval2.py's box_dE (blurred image relative to the cheek: 10*log2 luminance ratio, a and b offsets), split into
its three components and into bands (above the opening / opening / below, by the capture's lid landmarks). Writes a heat map (capture | render | luminance term | colour term).
usage: boxdiff.py <render_dir> <view> <out.jpg>"""
import cv2, numpy as np, sys
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
k = int(sys.argv[2]); cap = cv2.imread(f"{cm.D}/video_{k:06d}.jpg"); r = cv2.imread(f'{sys.argv[1]}/view_{k}.png', cv2.IMREAD_UNCHANGED); a = r[:, :, 3:] / 255.0
ren = cv2.resize((r[:, :, :3] * a + 200 * (1 - a)).astype(np.uint8), (720, 1280), interpolation=cv2.INTER_AREA); P = detect_landmarks(cap); yy, xx = np.mgrid[:1280, :720]; rel = []
def relimg(im, ck):
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2Lab); Y = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) + 1; ckl = cv2.cvtColor((ck[None, None] / 255).astype(np.float32), cv2.COLOR_BGR2Lab)[0, 0]
    return np.dstack([10 * np.log2(Y / (ck @ [0.114, 0.587, 0.299] + 1)), lab[..., 1] - ckl[1], lab[..., 2] - ckl[2]])
for im in (cap, ren):
    ck = np.median(np.vstack([im[int(P[i][1] - 12):int(P[i][1] + 12), int(P[i][0] - 12):int(P[i][0] + 12)].reshape(-1, 3) for i in (205, 425)]).astype(np.float32), 0); rel.append(relimg(cv2.GaussianBlur(im, (0, 0), 2), ck))
d = rel[1] - rel[0]; tiles = []
for side, corners, lids in (('R', (33, 133), (159, 145)), ('L', (263, 362), (386, 374))):
    ew = np.linalg.norm(P[list(corners)][0] - P[list(corners)][1]); cx, cy = P[list(corners)][:, 0].mean(), P[list(corners)][:, 1].mean(); box = (np.abs(xx - cx) < 0.65 * ew) & (np.abs(yy - cy) < 0.32 * ew)
    for nm, b in (('above', box & (yy < P[lids[0]][1] - 2)), ('opening', box & (yy >= P[lids[0]][1] - 2) & (yy <= P[lids[1]][1] + 2) & (np.abs(xx - cx) < 0.5 * ew)), ('below', box & (yy > P[lids[1]][1] + 2))):
        print(side, nm, 'px', int(b.sum()), 'dE', round(float(np.linalg.norm(d[b], axis=1).mean()), 1), 'mean lum term (render - capture)', round(float(d[b][:, 0].mean()), 1), '|lum|', round(float(np.abs(d[b][:, 0]).mean()), 1), 'a', round(float(d[b][:, 1].mean()), 1), 'b', round(float(d[b][:, 2].mean()), 1))
    x0, x1, y0, y1 = int(cx - 0.65 * ew), int(cx + 0.65 * ew), int(cy - 0.32 * ew), int(cy + 0.32 * ew); hm = lambda v, s: cv2.applyColorMap(np.clip(128 + v * s, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)
    tiles.append(np.hstack([cv2.resize(t, (416, 208), interpolation=cv2.INTER_NEAREST) for t in (cap[y0:y1, x0:x1], ren[y0:y1, x0:x1], hm(d[y0:y1, x0:x1, 0], 6), hm(np.linalg.norm(d[y0:y1, x0:x1, 1:], axis=2), 10))]))
cv2.imwrite(sys.argv[3], np.vstack(tiles))
