"""Scan-vs-mesh depth error through the calibrated capture cameras. usage: heatmap.py <fit.npz> <tag>
Rasterises the fitted skin mesh into each view's camera, compares with the raw depth frame inside the face mask."""
import sys, json, cv2, numpy as np
sys.path.insert(0, "gates"); import face_metrics as fm
fit, tag = sys.argv[1], sys.argv[2]
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; V = np.load(fit)["V"]; F = F[FM == 0]
views = json.load(open("l1_fit/views.json")); W, H = 720, 1280; tiles = []; res = {}
def zbuf(V, R, t, K):
    Xc = (V - t) @ R; fx, fy, cx, cy = K; z = Xc[:, 2]
    uv = np.stack([Xc[:, 0] / z * fx + cx, Xc[:, 1] / z * fy + cy], 1)
    tz = z[F].mean(1); order = np.argsort(-tz); Z = np.zeros((H, W), np.float32)
    pts = np.round(uv[F] * 8).astype(np.int32)
    for i in order:
        if tz[i] > 0.05: cv2.fillConvexPoly(Z, pts[i], float(tz[i]), shift=3)
    return Z
for k in ("201", "65", "429"):
    v = views[k]; Z = zbuf(V, np.array(v["R"]), np.array(v["t"]), v["K"])
    d = cv2.resize(np.load(f"l1_fit/depth_{k}.npy"), (W, H), interpolation=cv2.INTER_LINEAR) / 100.0
    img = cv2.imread(f"{D}/video_{int(k):06d}.jpg"); lm = fm.detect_landmarks(img)
    m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, cv2.convexHull(lm[:468].astype(np.int32)), 1)
    m = cv2.erode(m, np.ones((15, 15), np.uint8)); val = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 2]
    ok = (m > 0) & (Z > 0) & (d > 0.1) & (val > 95); e = (Z - d) * 1000  # + = mesh behind scan
    # depth discontinuities in the scan are unreliable
    g = cv2.morphologyEx(d, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)); ok &= g < 0.006
    a = np.abs(e[ok]); res[k] = dict(median=round(float(np.median(a)), 2), p90=round(float(np.percentile(a, 90)), 2), p98=round(float(np.percentile(a, 98)), 2), bias=round(float(np.median(e[ok])), 2), cover=round(float(ok.sum() / max((m > 0).sum(), 1)), 2))
    hm = cv2.applyColorMap(np.clip((e + 5) / 10 * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)
    out = (img * 0.35).astype(np.uint8); out[ok] = hm[ok]
    cv2.putText(out, f"f{k} med {res[k]['median']} p90 {res[k]['p90']} mm", (10, 370), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    tiles.append(out[330:1130])
cv2.imwrite(f"l1_fit/heat_{tag}.jpg", cv2.resize(np.hstack(tiles), None, fx=0.6, fy=0.6))
json.dump(res, open(f"l1_fit/heat_{tag}.json", "w"), indent=1); print(json.dumps(res))
