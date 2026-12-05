"""nose close-ups: photo vs clay render through the same calibrated camera. usage: python l1_fit/nosecrop.py TAG"""
import sys, cv2, numpy as np
sys.path.insert(0, "gates"); import face_metrics as fm
T = sys.argv[1]; D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"; rows = []
for f in (65, 265, 495):
    img = cv2.imread(f"{D}/video_{f:06d}.jpg"); r = cv2.imread(f"l1_fit/views_{T}/view_{f}.png"); r = cv2.resize(r, (img.shape[1], img.shape[0])); lm = fm.detect_landmarks(img)
    c = lm[[1, 2, 129, 358, 0, 17, 61, 291]]; x0, y0 = c.min(0) - 45; x1, y1 = c.max(0) + 35; x0, y0, x1, y1 = [int(v) for v in (x0, y0, x1, y1)]
    a, b = img[y0:y1, x0:x1], r[y0:y1, x0:x1]; s = 420 / a.shape[0]; rows.append(np.hstack([cv2.resize(a, (int(a.shape[1] * s), 420)), cv2.resize(b, (int(b.shape[1] * s), 420))]))
w = max(x.shape[1] for x in rows); cv2.imwrite(f"l1_fit/nosecrop_{T}.jpg", np.vstack([cv2.copyMakeBorder(x, 0, 0, 0, w - x.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for x in rows]))
