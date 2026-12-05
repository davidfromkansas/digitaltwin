"""Fuse many depth frames into one denoised face scan in the L1 mesh frame.
Each frame: MediaPipe landmarks -> rigid init, trimmed ICP to the current fitted mesh, then voxel-average.
Frames f%4==0 are fused (train); f%4==2 are only posed (held-out views for evaluation)."""
import sys, json, cv2, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, "gates"); import face_metrics as fm
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"
cal = json.load(open("takes_6/20261202_MySlate_6/depth_metadata.mhaical")); Kc = cal["IntrinsicMatrix"]
rw, rh = cal["IntrinsicMatrixReferenceDimensions"]["Width"], cal["IntrinsicMatrixReferenceDimensions"]["Height"]
W, H = 720, 1280; fx, fy, cx, cy = Kc[0] * W / rw, Kc[4] * H / rh, Kc[2] * W / rw, Kc[5] * H / rh
b = np.load("l1_fit/base.npz"); S = np.zeros(len(b["V"]), bool); S[np.unique(b["F"][b["FM"] == 0])] = True
Vm = np.load(sys.argv[1])["V"]; ref = Vm[S & b["vis"]]; tr = cKDTree(ref)
v65 = json.load(open("l1_fit/views.json"))["65"]; R65, t65 = np.array(v65["R"]), np.array(v65["t"])
L65 = np.load("l1_fit/cloud_65.npz")["L"].astype(np.float64) @ R65.T + t65
def umeyama(A, B):
    ca, cb = A.mean(0), B.mean(0); U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
    R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T; return R, cb - R @ ca
RIGID = [33, 133, 362, 263, 168, 6, 197, 195, 5, 4, 1, 2, 98, 327, 10, 151, 9, 8, 107, 336, 105, 334]
acc = []; poses = {}; log = []
for f in range(0, 674, 2):
    img = cv2.imread(f"{D}/video_{f:06d}.jpg"); lm = fm.detect_landmarks(img)
    if lm is None: continue
    d = cv2.resize(np.load(f"l1_fit/depth/depth_{f}.npy").astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) / 100.0
    m0 = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m0, cv2.convexHull(lm[:468].astype(np.int32)), 1); m = cv2.dilate(m0, np.ones((31, 31), np.uint8)); m0 = cv2.erode(m0, np.ones((25, 25), np.uint8))
    val = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 2]
    g = cv2.morphologyEx(d, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
    zf = np.median(d[(m > 0) & (d > 0)]); ok = (m > 0) & (d > 0.1) & (d < zf + 0.10) & ((val > 95) | (m0 > 0)) & (g < 0.008)
    ys, xs = np.where(ok); ys, xs = ys[::2], xs[::2]; z = d[ys, xs]; P = np.stack([(xs - cx) * z / fx, (ys - cy) * z / fy, z], 1).astype(np.float64)
    li = np.clip(lm.round().astype(int), 0, [W - 1, H - 1]); lz = d[li[:, 1], li[:, 0]]
    L = np.stack([(lm[:, 0] - cx) * lz / fx, (lm[:, 1] - cy) * lz / fy, lz], 1)
    u = [k for k in RIGID if abs(lz[k] - zf) < 0.06]
    if len(u) < 8: continue
    R, t = umeyama(L[u], L65[u])
    for it in range(40):
        X = P[::6] @ R.T + t; dd, j = tr.query(X); mk = dd < max(np.percentile(dd, 65), 0.0015)
        Ri, ti = umeyama(X[mk], ref[j[mk]]); R, t = Ri @ R, Ri @ t + ti
    X = P @ R.T + t; dd, _ = tr.query(X); med = float(np.median(dd)); ov = float((dd < 0.004).mean())
    yaw = float(np.degrees(np.arctan2(R[0, 2], R[1, 2])))
    good = med < 0.0016 and ov > 0.75
    log.append((f, round(med * 1000, 2), round(ov, 2), round(yaw, 1), good))
    if not good: continue
    poses[str(f)] = {"R": R.tolist(), "t": t.tolist(), "K": [fx, fy, cx, cy], "yaw": yaw, "train": f % 4 == 0}
    if f % 4 == 0: acc.append(X[dd < 0.008].astype(np.float32))
A = np.vstack(acc); key = np.round(A / 0.0008).astype(np.int64); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
inv = inv.ravel(); Q = np.stack([np.bincount(inv, A[:, i]) / cnt for i in range(3)], 1)[cnt >= 4]
np.save("l1_fit/fused_cloud.npy", Q); json.dump(poses, open("l1_fit/all_views.json", "w"))
yy = [l[3] for l in log if l[4]]
print("frames ok", len(poses), "/", len(log), "train", len(acc), "fused pts", len(Q), "yaw range", min(yy), max(yy))
print("rejected", [l[:4] for l in log if not l[4]][:30])
