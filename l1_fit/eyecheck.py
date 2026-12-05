"""Eye-opening sub-check in raw calibrated pixels (no iris re-alignment). usage: python l1_fit/eyecheck.py fitNN"""
import cv2, numpy as np, sys, json
sys.path.insert(0, "gates"); import face_metrics as fm
T = sys.argv[1]; D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames/"
reg = dict(eyes=[33, 133, 159, 145, 362, 263, 386, 374], nose=[1, 2, 48, 278, 168], mouth=[61, 291, 13, 14, 0, 17], jaw=[152, 172, 397, 234, 454])
tiles = []; rep = {}
for f, name in ((66, "front"), (438, "left30"), (254, "right30")):
    ph = cv2.imread(f"{D}video_{f:06d}.jpg"); a = fm.detect_landmarks(ph); row = []
    for tag, im in (("video", ph), ("clay", cv2.imread(f"gates/out_take6/m2_{T}/_m2_clay_{name}.png")), ("xview", cv2.imread(f"gates/out_take6/xv_{T}/xview_{f}.png"))):
        b = fm.detect_landmarks(im)
        if b is not None:
            d = np.linalg.norm(a - b, axis=1); ear = lambda p: float(np.linalg.norm(p[159] - p[145]) / np.linalg.norm(p[133] - p[33]) + np.linalg.norm(p[386] - p[374]) / np.linalg.norm(p[362] - p[263])) / 2
            rep[f"{name}_{tag}"] = dict({k: round(float(d[v].mean()), 1) for k, v in reg.items()}, ear=round(ear(b), 3))
        c = a[[33, 133, 362, 263]].mean(0).astype(int); y0 = c[1] - 70; x0 = max(c[0] - 170, 0); row.append(im[y0:y0 + 140, x0:x0 + 340])
    tiles.append(np.hstack(row))
cv2.imwrite(f"l1_fit/eyecrop_{T}.jpg", np.vstack(tiles)); print(json.dumps(rep))
