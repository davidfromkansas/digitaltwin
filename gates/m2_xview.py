"""M2 sub-gates in the calibrated capture cameras (held-out frames only).
A. scan-to-mesh depth error (mm) vs held-out depth frames (per-pixel error averaged over frames in mesh UV-free form: per-vertex mean).
C. cross-view reprojection: skin colours projected from frames >=25 deg away, rendered through each held-out camera,
   MediaPipe landmarks of render vs the real frame (same detector domain: both are photos of the same skin).
usage: python gates/m2_xview.py --fit l1_fit/fit.npz --fbx <head.fbx> --out <dir>"""
import argparse, json, os, subprocess, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import face_metrics as fm
BL = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"
ap = argparse.ArgumentParser(); ap.add_argument("--fit"); ap.add_argument("--fbx"); ap.add_argument("--out")
ap.add_argument("--clay", default=""); ap.add_argument("--tag", default=""); ap.add_argument("--eval", default="66,438,254"); ap.add_argument("--src", default="64,440,244"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; V = np.load(a.fit)["V"]; Fs = F[FM == 0]; n = len(V)
S = np.zeros(n, bool); S[np.unique(Fs)] = True; EYE = np.zeros(n, bool); EYE[np.unique(F[(FM == 3) | (FM == 4)])] = True; views = json.load(open("l1_fit/all_views.json")); W, H = 720, 1280
def vnorm(V):
    fn = np.cross(V[Fs[:, 1]] - V[Fs[:, 0]], V[Fs[:, 2]] - V[Fs[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, Fs[:, i], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
N = vnorm(V)
def project(v):
    R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; Xc = (V - t) @ R; z = Xc[:, 2]
    return np.stack([Xc[:, 0] / z * fx + cx, Xc[:, 1] / z * fy + cy], 1), z, R
def zbuf(uv, z):
    tz = z[Fs].mean(1); Z = np.zeros((H, W), np.float32); pts = np.round(uv[Fs] * 8).astype(np.int32)
    for i in np.argsort(-tz):
        if tz[i] > 0.05: cv2.fillConvexPoly(Z, pts[i], float(tz[i]), shift=3)
    return Z
def sample(f):
    v = views[str(f)]; uv, z, R = project(v); Z = zbuf(uv, z); img = cv2.imread(f"{D}/video_{f:06d}.jpg")
    ui = np.clip(np.round(uv).astype(int), 0, [W - 1, H - 1]); inside = (uv[:, 0] > 1) & (uv[:, 0] < W - 2) & (uv[:, 1] > 1) & (uv[:, 1] < H - 2)
    vis = (S & inside & (z < Z[ui[:, 1], ui[:, 0]] + 0.003)) | (EYE & inside); facing = np.where(EYE, 1.0, -(N @ R[:, 2]))
    col = cv2.GaussianBlur(img, (3, 3), 0)[ui[:, 1], ui[:, 0]][:, ::-1] / 255.0
    return col, np.where(vis, np.clip(facing, 0, 1) ** 2, 0), (uv, z, Z, vis)
# ---- A: depth error on held-out frames (per-vertex mean over frames -> sensor noise averages out)
ho = [int(k) for k, v in views.items() if not v["train"]][::3]; acc = np.zeros(n); cnt = np.zeros(n)
for f in ho:
    v = views[str(f)]; uv, z, R = project(v); Z = zbuf(uv, z); ui = np.clip(np.round(uv).astype(int), 0, [W - 1, H - 1])
    d = cv2.resize(np.load(f"l1_fit/depth/depth_{f}.npy").astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) / 100.0
    g = cv2.morphologyEx(d, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)); dz = d[ui[:, 1], ui[:, 0]]
    ok = S & (z < Z[ui[:, 1], ui[:, 0]] + 0.002) & (dz > 0.1) & (g[ui[:, 1], ui[:, 0]] < 0.006) & (-(N @ R[:, 2]) > 0.5) & (np.abs(z - dz) < 0.015)
    acc[ok] += (z - dz)[ok] * 1000; cnt[ok] += 1
src0 = sample(int(a.src.split(",")[0])); lm = fm.detect_landmarks(cv2.imread(f"{D}/video_{int(a.src.split(',')[0]):06d}.jpg"))
hull = cv2.convexHull(lm[:468].astype(np.int32)); uv0 = src0[2][0]
inface = np.array([cv2.pointPolygonTest(hull, (float(x), float(y)), False) >= 0 for x, y in uv0]) & src0[2][3]
m = inface & (cnt >= 8); e = acc[m] / cnt[m]
A = dict(verts=int(m.sum()), frames=len(ho), median_abs_mm=round(float(np.median(np.abs(e))), 2), p90_abs_mm=round(float(np.percentile(np.abs(e), 90)), 2), p98_abs_mm=round(float(np.percentile(np.abs(e), 98)), 2), bias_mm=round(float(np.median(e)), 2))
np.savez(os.path.join(a.out, "A_pervert.npz"), m=m, e=np.where(cnt > 0, acc / np.maximum(cnt, 1), 0))
A["pass"] = A["median_abs_mm"] <= 0.6 and A["p90_abs_mm"] <= 1.5
hm = cv2.imread(f"{D}/video_{int(a.src.split(',')[0]):06d}.jpg") // 3
for i in np.where(m)[0]:
    c = cv2.applyColorMap(np.uint8([[np.clip((acc[i] / cnt[i] + 3) / 6 * 255, 0, 255)]]), cv2.COLORMAP_JET)[0, 0].tolist(); cv2.circle(hm, (int(uv0[i, 0]), int(uv0[i, 1])), 3, c, -1)
cv2.putText(hm, f"scan-mesh mm: med {A['median_abs_mm']} p90 {A['p90_abs_mm']} (blue -3 .. red +3)", (10, 360), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
cv2.imwrite(os.path.join(a.out, "A_depth_heatmap.jpg"), hm[330:1130])
if not a.fbx: print(json.dumps({"A_depth": A})); sys.exit(0)  # depth-only quick mode
# ---- C: cross-view reprojection
ev = [int(x) for x in a.eval.split(",")]; sr = [int(x) for x in a.src.split(",")]; samples = {f: sample(f) for f in sr}; job = {"renders": []}
skin = np.median(samples[sr[0]][0][inface], 0)
for f in ev:
    use = [s for s in sr if abs(views[str(s)]["yaw"] - views[str(f)]["yaw"]) >= 25]
    wsum = sum(samples[s][1] for s in use); col = sum(samples[s][0] * samples[s][1][:, None] for s in use) / np.maximum(wsum, 1e-6)[:, None]
    col[wsum < 0.02] = skin; col = col ** 2.2; p = os.path.abspath(os.path.join(a.out, f"col_{f}.npy")); np.save(p, col)
    job["renders"].append(dict(views[str(f)], colors=p, out=os.path.abspath(os.path.join(a.out, f"xview_{f}.png")), src=use))
json.dump(job, open(os.path.join(a.out, "job.json"), "w"))
subprocess.run([BL, "-b", "--python", "l1_fit/xview_blender.py", "--", os.path.abspath(a.fbx), os.path.abspath(os.path.join(a.out, "job.json"))], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
C = {}; tiles = []; _l0 = fm.detect_landmarks(cv2.imread(f"{D}/video_{ev[0]:06d}.jpg")); unit = float(np.linalg.norm(_l0[468] - _l0[473]))
for vi, (j, f) in enumerate(zip(job["renders"], ev)):
    ph = cv2.imread(f"{D}/video_{f:06d}.jpg"); r = cv2.imread(j["out"], cv2.IMREAD_UNCHANGED); al = r[:, :, 3:4] / 255.0
    comp = (r[:, :, :3] * al + ph * 0.0 + 200 * (1 - al)).astype(np.uint8); res = fm.compare_faces(ph, comp); res["src_frames"] = j["src"]
    # same calibrated camera -> raw-pixel landmark error in % of the frontal inter-iris distance, no iris re-alignment
    res["cal"] = fm.compare_faces_calibrated(ph, comp, unit).get("nme_pct")
    # eyelid contour is geometry: measured on the untextured calibrated clay render (the cross-view texture paints lids from other gaze/blink states)
    cl = cv2.imread(os.path.join(a.clay, f"_m2_clay_{('front', 'left30', 'right30')[vi]}.png")) if a.clay else None
    res["clay_eyes"] = (fm.compare_faces_calibrated(ph, cl, unit).get("nme_pct") or {}).get("eyes") if cl is not None else None
    C[str(f)] = res; tiles.append(np.hstack([ph, comp, cv2.addWeighted(ph, 0.5, comp, 0.5, 0)])[330:1130])
cv2.imwrite(os.path.join(a.out, "C_xview.jpg"), cv2.resize(np.vstack(tiles), None, fx=0.6, fy=0.6))
def ok(r, front):
    if not r.get("detected") or not r.get("cal"): return False
    q, e, c = r["nme_pct"], r["ratio_err_pct"], r["cal"]
    good = c["nose"] <= 7.5 and c["mouth"] <= 6.5 and (r["clay_eyes"] is not None and r["clay_eyes"] <= 4)
    if front:  # iris-normalised proportions and the MediaPipe face oval are only meaningful frontally; turned views use the silhouette check
        good = good and e["face_w"] <= 5 and e["nose_len"] <= 7 and e["mouth_w"] <= 7 and c["jaw_contour"] <= 7 and q["eyes"] <= 4
    return bool(good)
rep = {"A_depth": A, "C_xview": {k: {"pass": ok(v, i == 0), "cal_nme_pct": v.get("cal"), "clay_eyes_nme_pct": v.get("clay_eyes"), "nme_pct": v.get("nme_pct"), "ratio_err_pct": v.get("ratio_err_pct"), "src": v["src_frames"]} for i, (k, v) in enumerate(C.items())}}
# ---- D: visible eye aperture (front), E: far-cheek silhouette (turned views, frames the silhouette fit never used)
sys.path.insert(0, "l1_fit"); import silh
E, sim = silh.run(V, ev[1:], save=False); cv2.imwrite(os.path.join(a.out, "E_silhouette.jpg"), sim); rep["E_silhouette"] = E
if a.tag:
    o = subprocess.run([sys.executable, "l1_fit/aperture.py", a.tag], capture_output=True, text=True).stdout; o = json.loads(o[o.index("{"):]); Dp = {k: v for k, v in o.items() if not k.startswith("video")}
    rep["D_aperture"] = dict(Dp, **{"pass": bool(Dp) and all(abs(v["h_err_pct"]) <= 10 and abs(v["w_err_pct"]) <= 10 and v["iou"] >= 0.6 for v in Dp.values())})
rep["pass"] = bool(A["pass"] and all(v["pass"] for v in rep["C_xview"].values()) and E["pass"] and rep.get("D_aperture", {}).get("pass", False))
json.dump(rep, open(os.path.join(a.out, "m2_xview_report.json"), "w"), indent=1); print(json.dumps(rep))
