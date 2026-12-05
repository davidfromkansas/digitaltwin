"""Pixel profiles through each iris, capture vs render, no landmark use beyond locating the iris centre in the capture. For each eye: luminance (relative to the cheek below
the eye, same pixels in both images) down the column through the iris centre and along the row through it, in steps of 1 capture px (averaged over 5 px across).
Prints, per eye: dark-run height on the column and width on the row (pixels with relative luminance < thr), and the profiles. usage: profile.py <render_dir> <view> [thr=0.45]"""
import cv2, numpy as np, sys
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
k = int(sys.argv[2]); thr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45; cap = cv2.imread(f"{cm.D}/video_{k:06d}.jpg"); P = detect_landmarks(cap); r = cv2.imread(f'{sys.argv[1]}/view_{k}.png')[:, :, :3]
r = cv2.resize(r, (cap.shape[1], cap.shape[0]), interpolation=cv2.INTER_AREA); Y = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(float)
def run(p, c):      # longest run below thr containing index c (or nearest)
    b = p < thr
    if not b[c]:
        j = np.where(b)[0]
        if not len(j): return 0, c, c
        c = j[np.argmin(np.abs(j - c))]
    i0 = c
    while i0 > 0 and b[i0 - 1]: i0 -= 1
    i1 = c
    while i1 < len(b) - 1 and b[i1 + 1]: i1 += 1
    return i1 - i0 + 1, i0, i1
res = {}
for nm, a, b, ic in (('R', 33, 133, 468), ('L', 362, 263, 473)):
    w = abs(P[a, 0] - P[b, 0]); cx, cy = [int(round(v)) for v in P[ic][:2]] if len(P) > 470 else [int(round(v)) for v in P[[a, b]].mean(0)[:2]]; h = int(w * 0.6); out = {}
    for tag, im in (('cap', Y(cap)), ('ren', Y(r))):
        ck = np.median(im[cy + int(w * 0.7):cy + int(w * 1.0), cx - int(w * 0.3):cx + int(w * 0.3)])
        col = im[cy - h:cy + h, cx - 2:cx + 3].mean(1) / ck; row = im[cy - 2:cy + 3, cx - int(w):cx + int(w)].mean(0) / ck
        out[tag] = (run(col, h), run(row, int(w)), col, row)
    for tag in ('cap', 'ren'):
        (hh, y0, y1), (ww, x0, x1), col, row = out[tag]; print(nm, tag, 'eye width px', round(float(w), 1), 'dark column', hh, f'({y0 - h}..{y1 - h})', 'dark row', ww, f'({x0 - int(w)}..{x1 - int(w)})', 'min', col.min().round(2))
    print(' col cap', ' '.join(f'{v:.1f}'[1:] if v < 1 else '1+' for v in out['cap'][2])); print(' col ren', ' '.join(f'{v:.1f}'[1:] if v < 1 else '1+' for v in out['ren'][2]))
