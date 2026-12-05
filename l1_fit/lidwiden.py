"""Eye-width sub-problem (closed loop): run after `aperture.py <tag>`; moves each lid-target loop's corners sideways by the
pixel gap between the video's and the render's visible eye-opening extents. usage: python l1_fit/lidwiden.py <tag> [gain]"""
import sys, json, numpy as np
E = json.load(open("l1_fit/aperture_ext.json")); g = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; L = np.load("l1_fit/lid_targets.npz"); idx, tg = L["idx"], L["tgt"].copy()
v = json.load(open("l1_fit/all_views.json"))["66"]; R, t = np.array(v["R"]), np.array(v["t"]); fx = v["K"][0]; rep = []
for e in range(2):  # EXT order: video_L, fit_L, video_R, fit_R (crop-local px)
    (v0, v1), (r0, r1) = E[2 * e], E[2 * e + 1]; d0, d1 = (v0 - r0) * g, (v1 - r1) * g
    for i in range(0, len(idx), 52):
        Xc = (tg[i:i + 52] - t) @ R; u = Xc[:, 0] / Xc[:, 2] * fx
        if (u.mean() > 0) != (e == 1): continue
        s = (u - u.min()) / (u.max() - u.min()); Xc[:, 0] += (d0 * (1 - s) + d1 * s) * Xc[:, 2] / fx; tg[i:i + 52] = Xc @ R.T + t
    rep.append((round(d0, 1), round(d1, 1)))
np.savez("l1_fit/lid_targets.npz", idx=idx, tgt=tg); print("corner shifts px (left end, right end) per eye:", rep)
