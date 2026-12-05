"""Capture (left) vs render (right), upper face crop (brows + eyes), one row per view. usage: face_cmp.py <render_dir> <out.jpg> [views...]"""
import cv2, numpy as np, sys
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
out = []
for k in [int(x) for x in sys.argv[3:]] or [408, 440, 288]:
    cap = cv2.imread(f"{cm.D}/video_{k:06d}.jpg"); P = detect_landmarks(cap); r = cv2.imread(f'{sys.argv[1]}/view_{k}.png'); x0, x1 = int(P[:, 0].min() - 10), int(P[:, 0].max() + 10); y0 = int(P[10][1]); y1 = int(P[4][1]); x0 = max(x0, 0); x1 = min(x1, 719)
    h = int(560 * (y1 - y0) / (x1 - x0)); out.append(np.hstack([cv2.resize(cap[y0:y1, x0:x1], (560, h), interpolation=cv2.INTER_CUBIC), cv2.resize(r[2 * y0:2 * y1, 2 * x0:2 * x1], (560, h), interpolation=cv2.INTER_AREA)]))
cv2.imwrite(sys.argv[2], np.vstack(out))
