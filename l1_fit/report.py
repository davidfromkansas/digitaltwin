import json, sys
r = json.load(open(f"gates/out_take6/xv_{sys.argv[1]}/m2_xview_report.json"))
print("pass", r["pass"], "A", r["A_depth"]); print("E", r["E_silhouette"]); print("D", r.get("D_aperture"))
for k, v in r["C_xview"].items(): print(k, v["pass"], "cal", v["cal_nme_pct"], "clay_eyes", v["clay_eyes_nme_pct"], "ratios", {x: v["ratio_err_pct"][x] for x in ("face_w", "nose_len", "mouth_w")})
