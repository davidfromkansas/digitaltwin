"""L4 skin eval. usage: eval.py <texture_color.png> <out_prefix>
1. Re-light check on held-out capture frames (not used to build the texture): for each, fit smooth lighting (2nd-order SH per channel on the normal, plus a white
   shine term on the mirror direction; 36 numbers per frame) to the capture given the texture,
   then compare texture*lighting with the capture at every visible face texel. Lighting can only explain smooth, normal-dependent brightness, so what is left is
   texture error: wrong colour, misplaced features, baked-in shadows that do not move with the light.
2. Baked-lighting check on the texture alone: left/right and forehead/chin balance of its low frequencies.
3. Sharpness: fine-detail energy of the texture against a single best frame projected the same way.
4. Fill seam: colour step across the border between captured and filled skin."""
import sys, json, cv2, numpy as np
sys.path.insert(0, "l4_skin"); import common as cm
tex, out = sys.argv[1], sys.argv[2]; T = cv2.imread(tex).astype(np.float32); S = T.shape[0]; g = cm.geo(S); ys, xs, X, N = g["ys"], g["xs"], g["X"], g["N"]
srcI = cv2.imread(tex.replace("_color.png", "_src.png"), 0); lin = lambda a: (np.clip(a, 0, 255) / 255) ** 2.2 * 255; srgb = lambda a: (np.clip(a, 0, 255) / 255) ** (1 / 2.2) * 255   # lighting is fitted in linear light, colour differences measured in sRGB/Lab
src = srcI[ys, xs] > 200; alb = T[ys, xs]; B = cm.sh_basis(N)
# the room light is close and the hair shades the forehead, so brightness also varies with position, not only with surface direction: 3 linear position terms are added.
# (this cannot hide a lopsided texture: checks 2 and 3 measure the texture's own left/right and top/bottom balance)
B = np.hstack([B, (X - X.mean(0)) / 0.1]).astype(np.float32)
REG = {"forehead": (.42, .58, .17, .24), "cheek_l": (.30, .38, .40, .50), "cheek_r": (.62, .70, .40, .50), "nose": (.47, .53, .36, .46), "upper_lip_skin": (.45, .55, .52, .55), "chin": (.44, .56, .62, .66),
       "temple_l": (.27, .33, .25, .33), "temple_r": (.67, .73, .25, .33), "jaw_l": (.34, .40, .56, .62), "jaw_r": (.60, .66, .56, .62)}
# downward-facing skin (under the lip, chin, jaw underside) is excluded from the re-light check: in the capture it is lit by shadow and orange bounce from his shirt
# (chin is +7 b* yellower than the cheeks in the capture but -3 in the front photo, where the shirt is grey), which smooth lighting cannot reproduce. It gets check 5 instead.
up = (N[:, 2] > -0.05) & (ys < 0.585 * S); src_all = src; src = src & up
u, v_ = xs / S, ys / S; rm = {n: (u > a) & (u < b) & (v_ > c) & (v_ < d) & src for n, (a, b, c, d) in REG.items()}
views = json.load(open("l4_skin/eval_views.json")); res = {"views": {}}; de_all = []; p95 = []; dbg = []
for k, v in views.items():
    col, w = cm.sample(k, X, N); m = src & (w > 0.2); s = np.nonzero(m)[0]; s = s[:: max(1, len(s) // 150000)]
    Br = cm.sh_basis(cm.refl(k, X, N)); cd, cs = cm.fit_light2(col[s], alb[s], B[s], Br[s]); a_, b_ = cm.shade2(cd, cs, B, Br); pred = np.clip(alb * a_ + b_, 0, 255); del Br
    # sharp shine the smooth shine term misses (forehead at grazing views is near-white in the frame): remove the part of the capture that is a blend towards white (the camera's highlight roll-off compresses the red channel first, so shine is not an equal offset in all channels).
    # Only a shift towards white is forgiven, so a texture that is too bright or the wrong hue still counts in full.
    wh = 255 - pred; ex = np.clip((np.clip(col - pred, None, 255) * wh).sum(1) / np.maximum((wh * wh).sum(1), 1), 0, 0.6); col = (col - 255 * ex[:, None]) / (1 - ex[:, None]); ex = ex * 255; r_shine = float(np.percentile((b_[:, 0] + ex)[m], 90))
    d = np.linalg.norm(cm.lab(col[m]) - cm.lab(pred[m]), axis=1); r = {"shine_p90": round(r_shine, 1), "yaw": round(v["yaw"], 1), "dE_median": round(float(np.median(d)), 2), "dE_p95": round(float(np.percentile(d, 95)), 2)}
    for n, q in rm.items():
        q = q & m
        # a region counts in a view only if at least 25% of it is seen there; a thin sliver at the far rim of the head is too little to judge. Skipped ones are listed.
        if 1000 < q.sum() < 0.25 * rm[n].sum(): r.setdefault("skipped_sliver", {})[n] = round(float(np.linalg.norm(cm.lab(np.median(col[q], 0)) - cm.lab(np.median(pred[q], 0)))), 1); continue
        if q.sum() > 1000: e = float(np.linalg.norm(cm.lab(np.median(col[q], 0)) - cm.lab(np.median(pred[q], 0)))); r[n] = round(e, 1); de_all.append(e)
    res["views"][k] = r; p95.append(r["dE_p95"])
    I = np.zeros((S, S, 3), np.float32); J = I.copy(); I[ys[m], xs[m]] = col[m]; J[ys[m], xs[m]] = pred[m]; c = (slice(int(.1 * S), int(.7 * S)), slice(int(.2 * S), int(.8 * S))); dbg.append(np.vstack([I[c], J[c], np.clip(np.abs(I[c] - J[c]) * 4, 0, 255)]))
cv2.imwrite(out + "_eval.jpg", cv2.resize(np.hstack(dbg), None, fx=0.3, fy=0.3).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
res["region_dE_mean"] = round(float(np.mean(de_all)), 2); res["region_dE_max"] = round(float(np.max(de_all)), 2); res["texel_dE_p95_worst"] = max(p95)
# 2. baked lighting
L = cv2.GaussianBlur(T.mean(2), (0, 0), S / 80); sm = srcI > 200
def box(n):
    a, b, c, d = REG[n]; sl = (slice(int(c * S), int(d * S)), slice(int(a * S), int(b * S))); return float(np.median(L[sl][sm[sl]]))
cl, cr, fh, ch = box("cheek_l"), box("cheek_r"), box("forehead"), box("chin")
res["tex_lr_asym_pct"] = round(abs(cl - cr) / ((cl + cr) / 2) * 100, 1); res["tex_forehead_over_chin"] = round(fh / ch, 3); res["tex_jaw_lr_asym_pct"] = round(abs(box("jaw_l") - box("jaw_r")) / ((box("jaw_l") + box("jaw_r")) / 2) * 100, 1)
# 3. sharpness vs the frontal-most single frame
k0 = min(cm.VIEWS, key=lambda k: abs(cm.VIEWS[k]["yaw"])); col, w = cm.sample(k0, X, N); I = np.zeros((S, S), np.float32); I[ys, xs] = col.mean(1); G = T.mean(2)
hp = lambda A: A - cv2.GaussianBlur(A, (0, 0), 3); mk = np.zeros((S, S), bool); q = (rm["cheek_l"] | rm["cheek_r"] | rm["forehead"]) & (w > 0.5); mk[ys[q], xs[q]] = True
res["sharpness_ratio"] = round(float(hp(G)[mk].std() / hp(I)[mk].std()), 2)
# 4. fill seam: Lab step between just-inside and just-outside the captured area (smoothed, so detail is ignored)
a = srcI.astype(np.float32) / 255; ins = (a > 0.9); outs = (a < 0.1); Tb = cv2.GaussianBlur(T, (0, 0), 6); band = cv2.dilate(ins.astype(np.uint8), np.ones((161, 161), np.uint8)) > 0
skinm = np.zeros((S, S), bool); skinm[ys, xs] = True; ring_out = band & outs & skinm; ring_in = (cv2.dilate(outs.astype(np.uint8), np.ones((161, 161), np.uint8)) > 0) & ins
res["fill_seam_dE"] = round(float(np.linalg.norm(cm.lab(np.median(Tb[ring_in], 0)) - cm.lab(np.median(Tb[ring_out], 0)))), 2)
# 5. chin colour against the front photo (grey shirt, no orange bounce): chin-minus-cheek chroma (a*, b*) of the texture vs the photo's (-4.7, -3.0)
def med(n):
    a_, b_, c_, d_ = REG[n]; sl = (slice(int(c_ * S), int(d_ * S)), slice(int(a_ * S), int(b_ * S))); return cm.lab(np.median(T[sl][sm[sl]], 0))[0]
dc = med("chin") - (med("cheek_l") + med("cheek_r")) / 2; res["chin_minus_cheek_ab"] = [round(float(dc[1]), 1), round(float(dc[2]), 1)]; res["chin_chroma_err_vs_photo"] = round(float(np.hypot(dc[1] + 4.7, dc[2] + 3.0)), 1)
# 6. lip colour: lip-minus-cheek Lab of the texture vs David's (mean of front photo and frontal capture frames, lipref.py). The lip fill is tinted to this target,
# so this check guards against regressions rather than proving likeness.
import lipref; _lo, _up = lipref.tex(T.astype(np.float32)); res["lip_dE_lower_upper"] = [round(float(np.linalg.norm(_lo - np.array([-14.6, 10.4, -5.5]))), 1), round(float(np.linalg.norm(_up - np.array([-19.6, 6.2, -3.7]))), 1)]
res["checks"] = {"lip_dE<=5": max(res["lip_dE_lower_upper"]) <= 5, "chin_chroma_err<=5": res["chin_chroma_err_vs_photo"] <= 5, "region_dE_mean<=3": res["region_dE_mean"] <= 3, "region_dE_max<=6": res["region_dE_max"] <= 6, "texel_dE_p95<=10": res["texel_dE_p95_worst"] <= 10,
                 "lr_asym<=5%": res["tex_lr_asym_pct"] <= 5 and res["tex_jaw_lr_asym_pct"] <= 5, "forehead/chin 0.92-1.15": 0.92 <= res["tex_forehead_over_chin"] <= 1.15,
                 "sharpness>=0.8": res["sharpness_ratio"] >= 0.8, "fill_seam_dE<=4": res["fill_seam_dE"] <= 4}
res["pass"] = all(res["checks"].values()); json.dump(res, open(out + "_eval.json", "w"), indent=1); print(json.dumps(res))
