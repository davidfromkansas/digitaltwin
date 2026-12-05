import cv2, numpy as np, sys
tag = sys.argv[1]; D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"
rows = []
for f in (201, 65, 429):
    v = cv2.imread(f"{D}/video_{f:06d}.jpg"); r = cv2.imread(f"l1_fit/views_{tag}/view_{f}.png", cv2.IMREAD_UNCHANGED)
    a = r[:, :, 3:4] / 255.0; rgb = r[:, :, :3]
    comp = (rgb * a + 255 * (1 - a)).astype(np.uint8)
    edge = cv2.Canny(cv2.cvtColor(comp, cv2.COLOR_BGR2GRAY), 40, 100); ov = v.copy(); ov[edge > 0] = (0, 255, 0)
    sil = cv2.Canny((a[:, :, 0] * 255).astype(np.uint8), 50, 100); ov[cv2.dilate(sil, np.ones((2, 2), np.uint8)) > 0] = (0, 0, 255)
    rows.append(np.hstack([v, comp, ov])[330:1130])
cv2.imwrite(f"l1_fit/overlay_{tag}.jpg", cv2.resize(np.vstack(rows), None, fx=0.6, fy=0.6))
