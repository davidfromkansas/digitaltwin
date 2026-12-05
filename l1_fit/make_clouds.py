"""Unproject take-6 depth frames to metric point clouds + 3D MediaPipe landmarks (camera space, metres)."""
import sys, json, cv2, numpy as np
sys.path.insert(0, "gates"); import face_metrics as fm
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6"
cal = json.load(open("takes_6/20261202_MySlate_6/depth_metadata.mhaical"))
K = cal["IntrinsicMatrix"]; rw, rh = cal["IntrinsicMatrixReferenceDimensions"]["Width"], cal["IntrinsicMatrixReferenceDimensions"]["Height"]
W, H = 720, 1280
fx, fy, cx, cy = K[0] * W / rw, K[4] * H / rh, K[2] * W / rw, K[5] * H / rh
out = {}
for f in (65, 201, 429, 265, 495):
    img = cv2.imread(f"{D}/Video_Frames/video_{f:06d}.jpg")
    d = np.load(f"l1_fit/depth_{f}.npy")
    d = cv2.resize(d, (W, H), interpolation=cv2.INTER_LINEAR) / 100.0
    lm = fm.detect_landmarks(img)
    if lm is None: print(f, "no landmarks"); continue
    hull = cv2.convexHull(lm.astype(np.int32)); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, hull, 1)
    m = cv2.dilate(m, np.ones((41, 41), np.uint8))
    zf = np.median(d[(m > 0) & (d > 0)])
    valid = (d > 0.1) & (d < zf + 0.12)
    ys, xs = np.where(valid & (m > 0)); ys, xs = ys[::3], xs[::3]
    z = d[ys, xs]; P = np.stack([(xs - cx) * z / fx, (ys - cy) * z / fy, z], 1)
    li = np.clip(lm.round().astype(int), 0, [W - 1, H - 1]); lz = d[li[:, 1], li[:, 0]]
    L = np.stack([(lm[:, 0] - cx) * lz / fx, (lm[:, 1] - cy) * lz / fy, lz], 1)
    np.savez(f"l1_fit/cloud_{f}.npz", P=P.astype(np.float32), C=img[ys, xs], L=L.astype(np.float32), L2=lm, K=[fx, fy, cx, cy])
    ipd = np.linalg.norm(L[468] - L[473]) * 1000
    print(f, "pts", len(P), "zface", round(float(zf), 3), "ipd_mm", round(float(ipd), 1), "bizygomatic_mm", round(float(np.linalg.norm(L[234] - L[454]) * 1000), 1))
