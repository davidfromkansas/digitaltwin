"""M2 aggregate verdict for a scan-fitted head (take 6). Combines the sub-gates; every one must pass.
Landmark/proportion checks come from the calibrated cross-view report (video skin projected on the mesh, rendered through the
capture camera) because the face-landmark detector is unreliable on untextured clay renders; the clay numbers are kept in
m2_report.json for reference. Eye symmetry is measured about the face's own midline (bridge/chin), not world x = 0.
usage: python gates/m2_final.py <tag>"""
import sys, json, subprocess, numpy as np
T = sys.argv[1]; f = np.load(f"l1_fit/{T}.npz"); V, bl = f["V"], f["lm_idx"]
def run(*a): return json.loads(subprocess.run([sys.executable, *a], capture_output=True, text=True).stdout.strip().splitlines()[-1])
m = json.load(open(f"gates/out_take6/m2_{T}/m2_report.json"))["metrics"]; xv = json.load(open(f"gates/out_take6/xv_{T}/m2_xview_report.json"))
mid = float(np.mean([V[bl[k], 0] for k in (168, 6, 152) if bl[k] >= 0])); en, ep = np.array(m["eye_neg_m"]), np.array(m["eye_pos_m"])
sym = dict(dx_mm=round(abs((ep[0] - mid) + (en[0] - mid)) * 1000, 2), dy_mm=m["dy_mm"], dz_mm=m["dz_mm"], midline_x_mm=round(mid * 1000, 2))
sym["pass"] = bool(max(sym["dx_mm"], sym["dy_mm"], sym["dz_mm"]) <= 2.0)
fr = xv["C_xview"]["66"]; n, r = fr["cal_nme_pct"], fr["ratio_err_pct"]
checks = {
    "eye_symmetry_within_2mm": sym,
    "ipd_55_78mm": {"ipd_mm": m["ipd_mm"], "pass": bool(55 <= m["ipd_mm"] <= 78)},
    "face_width_and_jaw": {"face_w_err_pct": r["face_w"], "jaw_nme_pct": n["jaw_contour"], "pass": bool(r["face_w"] <= 5 and n["jaw_contour"] <= 7)},
    "nose_proportions": {"nose_len_err_pct": r["nose_len"], "nose_nme_pct": n["nose"], "pass": bool(r["nose_len"] <= 7 and n["nose"] <= 7.5)},
    "mouth_proportions": {"mouth_w_err_pct": r["mouth_w"], "mouth_nme_pct": n["mouth"], "pass": bool(r["mouth_w"] <= 7 and n["mouth"] <= 6.5)},
    "eye_contour": {"eyes_nme_pct": n["eyes"], "clay_eyes_nme_pct": fr["clay_eyes_nme_pct"], "pass": bool(n["eyes"] <= 4 and fr["clay_eyes_nme_pct"] <= 4)},  # eye opening itself: see eye_aperture (the projected-skin render has no eyeball texture, so its eye-aspect ratio is meaningless)
    "heldout_depth": xv["A_depth"], "cross_view_3_frames": {"pass": bool(all(xv["C_xview"][k]["pass"] for k in xv["C_xview"]))},
    "eye_aperture": xv["D_aperture"], "far_side_silhouette": xv["E_silhouette"],
    "mesh_integrity": {k: v for k, v in run("l1_fit/meshq.py", f"l1_fit/{T}.npz").items() if k != "new_fold_centroids_mm"},
    "lower_nose_smoothness": run("l1_fit/noseq.py", f"l1_fit/{T}.npz"), "lip_profile_vs_scan": run("l1_fit/lipprofile.py", f"l1_fit/{T}.npz", T),
}
rep = {"milestone": "M2_Shape", "layer": "L1", "tag": T, "numeric_pass": bool(all(c["pass"] for c in checks.values())), "visual_review": "pending (grey-model review by a person is required before M2 is frozen)", "checks": checks}
json.dump(rep, open(f"gates/out_take6/m2_final_{T}.json", "w"), indent=1); print(json.dumps({"numeric_pass": rep["numeric_pass"], **{k: c["pass"] for k, c in checks.items()}}))
for k, c in checks.items():
    if not c["pass"]: print("FAIL", k, json.dumps(c)[:300])
