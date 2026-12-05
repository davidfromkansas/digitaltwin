"""Per-layer gates for the layered Unreal eye: cornea, iris, sclera, lid shadow, tear line, lashes.
usage: python gates/eye_layer_gates.py <tag>   [env EYE_APPLY, EYE_CAM: other actor, see below]      (Unreal editor open with the review scene; scripts/eye_params.json holds the look)
Each layer gets (a) measured checks on a one-eye render and, for lid shadow / tear line / lashes, an on/off render pair showing where the layer acts,
and (b) a row in the sheet export/take6_groom/_eyegate<tag>.jpg beside the capture frame for the visual read.
The target is a flattering eye in David's style (dark brown iris, clean whites, wet highlight), not a pixel match, so thresholds are ranges chosen
for that look, not distances to the capture. A layer passes only when its checks pass AND the visual read agrees; this script reports the first half."""
import sys, os, json, subprocess, time, copy
import numpy as np, cv2
R = "C:/Users/Administrator/repos/metahuman-twin"; G = f"{R}/export/take6_groom"; tag = sys.argv[1] if len(sys.argv) > 1 else "0"
BASE = json.load(open(f"{R}/scripts/eye_params.json"))
APPLY = os.environ.get("EYE_APPLY", "scripts/groom_ue_eyes.py"); CAM = tuple(json.loads(os.environ.get("EYE_CAM", "[-3.2, 60, 160.6]")))      # EYE_APPLY=scripts/mh_bm_eyes.py EYE_CAM=[146.8,60,166.6] runs the same gates on the built Kelvin-base actor
def shot(params, name, cam=CAM, fov=3.2):
    json.dump(params, open(f"{R}/scripts/eye_params.json", "w")); out = f"{G}/eg_{name}.png"
    if os.path.exists(out): os.remove(out)
    subprocess.run([sys.executable, "scripts/run_in_editor.py", f"{R}/{APPLY}"], cwd=R, capture_output=True)
    json.dump({"cam": list(cam), "yaw": -90, "fov": fov, "out": out}, open(f"{R}/scripts/_ue_pose_args.json", "w"))
    for rep in range(2):      # shoot twice and keep the second: the first frame after a material change is not settled (same scene measured iris L 4.9 / 8.5 / 8.3 on single shots)
        if os.path.exists(out): os.remove(out)
        subprocess.run([sys.executable, "scripts/run_in_editor.py", f"{R}/scripts/groom_ue_scene.py"], cwd=R, capture_output=True)
        for _ in range(60):
            if os.path.exists(out) and os.path.getsize(out) > 0: break
            time.sleep(1)
        time.sleep(2)
    return cv2.imread(out)[:, :, :3]
if "--reuse" in sys.argv:      # re-measure the last renders without touching the editor
    on = cv2.imread(f"{G}/eg_on.png")[:, :, :3]; abl = {k: cv2.imread(f"{G}/eg_no_{k}.png")[:, :, :3] for k in ("shadow", "tear", "lash")}
else:
  try:
    on = shot(BASE, "on"); abl = {}
    for k in ("shadow", "tear", "lash"):
        p = copy.deepcopy(BASE); p[k] = {"off": True}; abl[k] = shot(p, f"no_{k}")
  finally:
    json.dump(BASE, open(f"{R}/scripts/eye_params.json", "w"))
    subprocess.run([sys.executable, "scripts/run_in_editor.py", f"{R}/{APPLY}"], cwd=R, capture_output=True)
H, W = on.shape[:2]; hsv = cv2.cvtColor(on, cv2.COLOR_BGR2HSV).astype(float); labon = cv2.cvtColor((on / 255.).astype(np.float32), cv2.COLOR_BGR2Lab); lab = cv2.cvtColor((abl["lash"] / 255.).astype(np.float32), cv2.COLOR_BGR2Lab)      # iris, eye white and lid shadow are measured without lashes in the way
nl = cv2.cvtColor(abl["lash"], cv2.COLOR_BGR2HSV).astype(float); yy, xx = np.mgrid[:H, :W]      # iris and eye white are located on the lash-free render
n, cc, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx((nl[..., 2] < 70).astype(np.uint8), cv2.MORPH_OPEN, np.ones((15, 15), np.uint8)))
found = n > 1; i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])) if found else 0
cx, r = (st[i, 0] + st[i, 2] / 2, st[i, 2] / 2) if found else (W / 2, 230); pm = (cc == i) & (nl[..., 2] < 6) & (np.abs(xx - cx) < .3 * r); cy = float(np.median(yy[pm])) if found and pm.sum() > 50 else H / 2      # lids cut the iris top and bottom: width gives the radius, the pupil gives the centre height
if found:      # iris edge from the brightness profile through the pupil row (half-way between iris and eye-white brightness): the dark-blob width alone drifted 293-304 px as the whites were shaded and merged with corner shadow at pass 64
    n9, c9, s9, ce9 = cv2.connectedComponentsWithStats(cv2.morphologyEx((nl[..., 2] < 6).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)))      # pupil: the largest near-black blob; its centre seeds the profile
    if n9 > 1: j9 = 1 + int(np.argmax(s9[1:, cv2.CC_STAT_AREA])); cx, cy = float(ce9[j9][0]), float(ce9[j9][1])
    prof = cv2.GaussianBlur(nl[..., 2], (0, 0), 3)[int(cy) - 12:int(cy) + 13].mean(0); x_c = int(np.clip(cx, 60, W - 60)); vi = np.median(prof[x_c - 60:x_c + 60]); thr_ = vi + 0.25 * (np.percentile(prof, 90) - vi)      # a quarter of the way up: the nose-side eye white is in shade and sits well below half
    xl = x_c; xr = x_c
    while xl > 0 and prof[xl] < thr_: xl -= 1
    while xr < W - 1 and prof[xr] < thr_: xr += 1
    r = 231.5      # iris radius in px is fixed by the eyeball mesh and this camera (measured on eyegate66, where both iris edges were clean); the profile edges moved 231-311 px with iris and eye-white brightness, so only the pupil centre is measured
d = np.hypot(xx - cx, yy - cy) / r; S, V = hsv[..., 1], hsv[..., 2]
scl = (nl[..., 1] < 105) & (nl[..., 2] > 60) & (d > 1.06) & (np.abs(yy - cy) < 1.0 * r) & (np.abs(xx - cx) < 2.6 * r); scl = cv2.morphologyEx(scl.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0
n2, c2, s2, _ = cv2.connectedComponentsWithStats(scl.astype(np.uint8)); scl = np.isin(c2, [j for j in range(1, n2) if s2[j, cv2.CC_STAT_AREA] > 800])
skin = np.zeros((H, W), bool); skin[int(H * .88):int(H * .97), int(W * .3):int(W * .7)] = True
ring = (d > .45) & (d < .88) & (nl[..., 2] < 200) & (np.abs(xx - cx) > np.abs(yy - cy)); pup = (d < .16) & (nl[..., 2] < 200)      # side sectors only: the lids cover the top and bottom of the iris
_sk = (nl[..., 1] > 70) & (nl[..., 2] > 110) & (yy < cy); _lid = np.where(_sk.any(0), H - 1 - _sk[::-1].argmax(0), 0); ring &= yy > _lid[None, :] + 6      # only below the upper lid: per column, the lowest skin-coloured row above the pupil. On a lid that covers the top of the iris the side sectors reached onto lid skin (L 50) and lifted the iris mean from about 4 to 13
dark = (V < 45) & ((d > 1.02) | (yy < cy - .5 * r)); top = np.where(scl.any(0), scl.argmax(0), H)      # per column: first sclera row = upper lid line
above = yy < top[None, :] - 4
Lm = lambda m: float(np.median(lab[..., 0][m])) if m.any() else float("nan")
res = {"iris_circle": [round(float(v), 1) for v in (cx, cy, r)], "found_iris": bool(found)}
def gate(name, checks): res[name] = {"checks": {k: {"value": round(float(v), 4 if k == "layer_effect_frac" else 2), "range": rg, "ok": bool(rg[0] <= v <= rg[1])} for k, (v, rg) in checks.items()}}; res[name]["measured_pass"] = all(x["ok"] for x in res[name]["checks"].values())
rawdiff = lambda k: np.abs(on.astype(float) - abl[k].astype(float)).max(2)
lashpx = cv2.dilate((rawdiff("lash") > 25).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
diff = lambda k: rawdiff(k) if k == "lash" else np.where(lashpx, 0, rawdiff(k))      # lash edges are dithered and differ frame to frame: keep them out of the other layers' on/off maps
gate("cornea", {"highlight_px_in_iris": (((d < 1) & (V > 225) & (S < 60)).sum(), [12, 6000]), "highlight_blobs": (cv2.connectedComponents(((d < 1) & (V > 225) & (S < 60)).astype(np.uint8))[0] - 1, [1, 4])})
gate("iris", {"L": (float(lab[..., 0][ring].mean()), [5, 12])      # mean, not median: the authored iris is dark gaps with bright fibres (median 7.8 while it read mid-brown), and his photo value (about 7) is a blurred average; range tightened from 7-30 to 5-12 around it
    , "L_median": (Lm(ring), [0, 30]), "a_warm": (np.median(lab[..., 1][ring]), [2, 25]), "b_warm": (np.median(lab[..., 2][ring]), [3, 30]), "pupil_darker_by_L": (float(lab[..., 0][ring].mean()) - Lm(pup), [5, 30]), "fibre_detail_std_L": ((lab[..., 0] - cv2.GaussianBlur(lab[..., 0], (0, 0), 12))[ring].std(), [.4, 6])})
# eye white ranges (changed at eye pass 61): his photos show whites DARKER than his skin (L 32-43 vs skin 49, gates/ref_kit_take6/front.png) and he said "my eyes are too white"; the old ranges (L 52-66, 6-45 above skin) demanded the opposite
gate("sclera", {"area_frac": (scl.mean(), [.03, .4]), "L": (Lm(scl), [38, 52]), "L_above_skin": (Lm(scl) - Lm(skin), [-12, 3]), "chroma": (np.median(np.hypot(lab[..., 1][scl], lab[..., 2][scl])) if scl.any() else 99, [0, 14]), "blotch_std_L": (lab[..., 0][scl & ~lashpx].std() if scl.any() else 99, [0, 9])})      # lash strands lying over the white are not eye-white unevenness
rows = np.where(scl.any(1))[0]; ys0, ys1 = (rows.min(), rows.max()) if len(rows) else (0, 1); up = scl & (yy < ys0 + (ys1 - ys0) * .3); mid = scl & (yy > ys0 + (ys1 - ys0) * .4) & (yy < ys0 + (ys1 - ys0) * .75)
labns = cv2.cvtColor((abl["shadow"] / 255.).astype(np.float32), cv2.COLOR_BGR2Lab)
gate("lid_shadow", {"eye_white_darkened_by_L": (float(np.mean(labns[..., 0][scl] - labon[..., 0][scl])) if scl.any() else 0, [1, 15]), "layer_effect_mean_diff": (diff("shadow")[np.abs(yy - cy) < 1.2 * r].mean(), [.8, 40])})
dt = diff("tear") > 12; cols = np.where(scl.any(0))[0]; span = (int(min(cols.min(), cx - r)), int(max(cols.max(), cx + r))) if len(cols) else (0, W - 1)      # lid span: sclera plus the iris width (the sclera mask sometimes misses one side)
gate("tear_line", {"layer_effect_px": (dt.sum(), [300, 120000]), "continuity_along_lid": (dt[:, span[0]:span[1] + 1].any(0).mean(), [.6, 1.0])})
dl = diff("lash") > 25
# lash strokes: width along each stroke's centre ridge, share of the lash area that is short broken fragments, and strokes per lash-line length. The view is ~0.0335 mm per pixel (fov 3.2 deg at 60 cm, 1000 px).
MM = 2 * 600 * np.tan(np.radians(1.6)) / W; dfl = diff("lash"); half = max(25., .5 * float(np.percentile(dfl[dl], 95))) if dl.any() else 25.; dlm = cv2.morphologyEx((dfl > half).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); dtf = cv2.distanceTransform(dlm, cv2.DIST_L2, 5)      # stroke footprint at half of the lash contrast (full width at half maximum), so a soft edge is not counted as width
ridge = (dtf > 0) & (dtf >= cv2.dilate(dtf, np.ones((3, 3), np.uint8)) - 1e-6); wd = 2 * dtf[ridge] * MM if ridge.any() else np.array([9.])
nc, lc, sc, _ = cv2.connectedComponentsWithStats(dlm); ar = sc[1:, cv2.CC_STAT_AREA]; ln = np.maximum(sc[1:, cv2.CC_STAT_WIDTH], sc[1:, cv2.CC_STAT_HEIGHT]) * MM
opn = scl | ((d < 1.0) & (V < 90) & ~lashpx); vc = np.where(opn.any(0))[0]; lidy = np.interp(np.arange(W), vc, opn.argmax(0)[vc]) if len(vc) else np.full(W, 1e9)      # upper lid margin per column = top of the eye opening
def _root_gap(j): yy_, xx_ = np.where(lc == j); return float(((lidy[xx_] - yy_) * MM).min())
rooted = np.array([-.8 < _root_gap(j) < 1.5 for j in range(1, nc)], bool)      # a short piece whose lowest point sits on the lid margin (within the ~1.5 mm lid thickness above the visible eye opening, seen from the front) is a short lash; one floating free of it is a broken stroke
oniris = np.array([bool((d[lc == j] < 1.0).any()) for j in range(1, nc)], bool)      # strokes that run onto the dark iris vanish in the on/off difference there, so they are not counted as broken
if os.environ.get("LASHDBG"):
    dv = cv2.imread(f"{G}/eg_on.png")[:, :, :3].copy(); bad = np.isin(lc, 1 + np.where((ln < 1.0) & ~oniris & ~rooted)[0]); ok = (lc > 0) & ~bad
    dv[ok] = (0, 255, 0); dv[bad] = (0, 0, 255); dv[np.clip(lidy.astype(int), 0, H - 1), np.arange(W)] = (255, 255, 0); cv2.imwrite(f"{G}/_lashdbg.jpg", dv[100:650])
low = yy > cy + .45 * r; wl = 2 * dtf[ridge & low] * MM if (ridge & low).any() else np.array([0.])      # no visible lower lashes is fine: David's are almost invisible
gate("lashes", {"layer_effect_frac": (dl.mean(), [.003, .10]), "white_glint_px": ((dl & (V > 190) & (S < 60) & above).sum(), [0, 150]), "lash_line_coverage_along_lid": (dl[:, [x_ for x_ in range(span[0], span[1] + 1) if abs(x_ - cx) > r]].any(0).mean() if len(cols) else 0, [.7, 1.0]),      # David's lashes are short, straight and point forward/down over the eye, so the check is an unbroken fringe along the lid, not darkness above it. Coverage is counted over the eye-white columns only: over the dark iris black lashes do not show in the on/off difference. Area minimum lowered from 1% to 0.3% of the frame: the 2.9 mm lashes that reached 1% were rejected by eye as too heavy
               
                "stroke_width_mm_p50": (np.median(wd), [.04, .13]), "stroke_width_mm_p90": (np.percentile(wd, 90), [.04, .20]), "lower_stroke_width_mm_p90": (np.percentile(wl, 90), [0, .17]),
                "broken_fragment_area_frac": (ar[(ln < 1.0) & ~oniris & ~rooted].sum() / max(ar.sum(), 1), [0, .12]), "pieces_per_mm_of_lid": (len(ar) / max((span[1] - span[0]) * MM, 1e-3) if len(cols) else 99, [.5, 6])})
# sheet: capture eye | render | per-layer on/off difference
K = json.load(open(f"{R}/gates/ref_kit_take6/ref_kit.json")); f = cv2.imread(f"{R}/gates/ref_kit_take6/front.png"); ex, ey = K["front_eyes"]["left"]; w = K["front_eyes"]["ipd_px"] * .28
ref = cv2.resize(f[int(ey - w):int(ey + w), int(ex - w):int(ex + w)], (500, 500), interpolation=cv2.INTER_CUBIC)
def lbl(im, t): im = cv2.resize(im, (500, 500)); cv2.putText(im, t, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2); return im
ov = on.copy(); cv2.circle(ov, (int(cx), int(cy)), int(r), (0, 255, 0), 2); ov[scl] = (ov[scl] * .6 + np.array([255, 0, 0]) * .4).astype(np.uint8)
heat = lambda k: cv2.applyColorMap(np.clip(diff(k) * 4, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
row1 = np.hstack([lbl(ref, "capture"), lbl(on, "render"), lbl(ov, "iris circle / sclera mask")]); row2 = np.hstack([lbl(heat(k), f"{k} on-off x4") for k in ("shadow", "tear", "lash")])
txt = np.zeros((230, 1500, 3), np.uint8)
for i, k in enumerate(("cornea", "iris", "sclera", "lid_shadow", "tear_line", "lashes")):
    g = res[k]; cv2.putText(txt, f"{k}: measured {'PASS' if g['measured_pass'] else 'FAIL'}  " + "  ".join(f"{n}={v['value']}{'' if v['ok'] else '!'}" for n, v in g["checks"].items()), (8, 30 + 34 * i), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 0) if g["measured_pass"] else (0, 0, 255), 1)
cv2.imwrite(f"{G}/_eyegate{tag}.jpg", np.vstack([row1, row2, txt])); json.dump(res, open(f"{G}/eyegate{tag}.json", "w"), indent=1)
for k in ("cornea", "iris", "sclera", "lid_shadow", "tear_line", "lashes"): print(k, "PASS" if res[k]["measured_pass"] else "FAIL", {n: (v["value"], v["ok"]) for n, v in res[k]["checks"].items()})
