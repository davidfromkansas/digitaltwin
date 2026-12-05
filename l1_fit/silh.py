"""Far-side face silhouette sub-check (cheek/jaw outline against the wall) in turned calibrated views: horizontal distance
between the video's wall/skin edge and the projected mesh outline, per image row from brow to chin, in % of the frontal
inter-iris distance. usage: python l1_fit/silh.py fit.npz frameA,frameB [tag]   (writes l1_fit/silh_rows_<frame>.npy)"""
import cv2, numpy as np, sys, json
sys.path.insert(0, "gates"); import face_metrics as fm
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames/"
def run(V, frames, tag=None, F=None, views=None, save=True):
    if F is None: b = np.load("l1_fit/base.npz"); F = b["F"][b["FM"] == 0]  # skin only: lash cards are not outline
    if views is None: views = json.load(open("l1_fit/all_views.json"))
    a0 = fm.detect_landmarks(cv2.imread(f"{D}video_000066.jpg")); unit = float(np.linalg.norm(a0[468] - a0[473])); rep = {}; tiles = []
    for f in frames:
        ph = cv2.imread(f"{D}video_{f:06d}.jpg"); H, W = ph.shape[:2]; v = views[str(f)]; R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]
        Xc = (V - t) @ R; uv = np.stack([Xc[:, 0] / Xc[:, 2] * fx + cx, Xc[:, 1] / Xc[:, 2] * fy + cy], 1); m = np.zeros((H, W), np.uint8)
        for tri in np.round(uv[F] * 8).astype(np.int32): cv2.fillConvexPoly(m, tri, 1, shift=3)
        al = m > 0; a = fm.detect_landmarks(ph); lab = cv2.cvtColor(cv2.GaussianBlur(ph, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(float)
        nose = a[1]; side = -1 if abs(a[234][0] - nose[0]) < abs(a[454][0] - nose[0]) else 1  # far side = the narrower half
        y0, y1 = int(a[105][1]), int(a[152][1] - 0.3 * unit);  # stop above the chin: below it the outline is neck/shoulder
        errs = []; rows = []; vis = ph.copy()
        for y in range(y0, y1, 2):
            xs = range(0, int(nose[0])) if side < 0 else range(W - 1, int(nose[0]), -1); xr = next((x for x in xs if al[y, x]), None)
            if xr is None or xr < 28 or xr > W - 29: continue
            lo, hi = xr - 25, xr + 25  # video edge = strongest wall/skin colour step within +-25 px (12% of unit) of the mesh outline
            g = np.linalg.norm(lab[y, lo + 3:hi + 3] - lab[y, lo - 3:hi - 3], axis=1); xv = lo + int(np.argmax(g))
            errs.append((xr - xv) * side); rows.append((y, xv, xr, side)); cv2.circle(vis, (xv, y), 1, (0, 255, 0), -1); cv2.circle(vis, (xr, y), 1, (0, 0, 255), -1)
        e = np.array(errs) / unit * 100
        if save: np.save(f"l1_fit/silh_rows_{f}.npy", np.array(rows))
        rep[str(f)] = dict(rows=len(e), mean_abs_pct=round(float(np.abs(e).mean()), 2), p90_abs_pct=round(float(np.percentile(np.abs(e), 90)), 2), bias_pct=round(float(np.median(e)), 2)); tiles.append(vis[330:1130])
    rep["pass"] = all(v["mean_abs_pct"] <= 3.0 and v["p90_abs_pct"] <= 7.0 for v in rep.values())
    return rep, np.hstack(tiles)
if __name__ == "__main__":
    rep, im = run(np.load(sys.argv[1])["V"], [int(x) for x in sys.argv[2].split(",")])
    if len(sys.argv) > 3: cv2.imwrite(f"l1_fit/silh_{sys.argv[3]}.jpg", im)
    print(json.dumps(rep))
