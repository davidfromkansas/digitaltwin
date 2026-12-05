"""Eye strip, capture over render, cut at the same pixel box in both (box from the capture's landmarks; the cameras are the same). usage: strip.py <render_dir> <out.jpg>"""
import cv2, numpy as np, sys, os, glob
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
rows = []
for f in sorted(glob.glob(sys.argv[1] + '/view_*.png')):
    k = int(os.path.basename(f)[5:-4]); cap = cv2.imread(f"{cm.D}/video_{k:06d}.jpg"); P = detect_landmarks(cap); r = cv2.imread(f, cv2.IMREAD_UNCHANGED); a = r[:, :, 3:] / 255.0
    ren = cv2.resize((r[:, :, :3] * a + 200 * (1 - a)).astype(np.uint8), (720, 1280), interpolation=cv2.INTER_AREA); c = P[[33, 133, 362, 263]].mean(0).astype(int); w = int(np.ptp(P[[33, 263], 0]) * 0.75)
    for im in (cap, ren): rows.append(cv2.resize(im[c[1] - w // 3:c[1] + w // 3, max(c[0] - w, 0):c[0] + w], (960, 320), interpolation=cv2.INTER_CUBIC))
cv2.imwrite(sys.argv[2], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
