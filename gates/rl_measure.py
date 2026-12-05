"""Measure real (RigLogic-evaluated) expressions from rl_eval.py output. usage: rl_measure.py <rl.npz> [<template rl.npz>]"""
import sys, json, numpy as np
def measure(path):
    d = np.load(path, allow_pickle=False); H = "head_lod0_mesh"; N = d[f"neutral__{H}"].astype(float); top = d["head_top_joint"]
    ext = N.max(0) - N.min(0); up = int(np.argmax([ext[1], ext[2]])) + 1; fwd = 3 - up  # DNA is in cm; x is left-right
    sel = lambda *k: np.array([any(t in n for t in k) for n in top])
    def gap(P, a, b, cx, half=0.4):  # vertical opening at the centre column, in mm
        ia = np.where(sel(a) & (np.abs(N[:, 0] - cx) < half))[0]; ib = np.where(sel(b) & (np.abs(N[:, 0] - cx) < half))[0]
        if not len(ia) or not len(ib): return None
        lo, hi = (ia, ib) if N[ia, up].mean() < N[ib, up].mean() else (ib, ia)
        return round(float(P[hi, up].min() - P[lo, up].max()) * 10, 2)
    eyes = {s: d[f"neutral__eye{s}_lod0_mesh"].astype(float).mean(0) for s in ("Left", "Right")}
    out = {"up_axis": "xyz"[up], "head_height_mm": round(float(ext[up]) * 10, 1)}
    for tag in ("neutral", "blink", "jaw_open", "smile", "brows_up", "look_left", "pucker"):
        P = d[f"{tag}__{H}"].astype(float); mv = np.linalg.norm(P - N, axis=1) * 10
        r = {"max_disp_mm": round(float(mv.max()), 2), "moved_gt_0p5mm": int((mv > 0.5).sum()), "nan": bool(np.isnan(P).any()),
             "lip_gap_mm": gap(P, "LipUpper", "LipLower", float(N[sel("LipUpper", "LipLower"), 0].mean())),
             "lid_gap_L_mm": gap(P, "L_EyelidUpper", "L_EyelidLower", eyes["Left"][0]), "lid_gap_R_mm": gap(P, "R_EyelidUpper", "R_EyelidLower", eyes["Right"][0])}
        for s in ("Left", "Right"):
            E = d[f"{tag}__eye{s}_lod0_mesh"].astype(float); E0 = d[f"neutral__eye{s}_lod0_mesh"].astype(float)
            r[f"eye{s}_centre_shift_mm"] = round(float(np.linalg.norm(E.mean(0) - E0.mean(0))) * 10, 2)
            c = E0.mean(0); a = (E0 - c)[:, [0, up, fwd]]; b = (E - E.mean(0))[:, [0, up, fwd]]
            U, _, Vt = np.linalg.svd(b.T @ a); Rm = U @ Vt; r[f"eye{s}_yaw_deg"] = round(float(np.degrees(np.arctan2(Rm[0, 2], Rm[2, 2]))), 1)
        c = N[sel("LipCorner")]; cL, cR = np.where(sel("L_LipCorner"))[0], np.where(sel("R_LipCorner"))[0]
        if len(cL) and len(cR): r["mouth_corner_rise_mm"] = [round(float((P[i, up] - N[i, up]).mean()) * 10, 2) for i in (cL, cR)]; r["mouth_width_change_mm"] = round(float(abs(P[cL, 0].mean() - P[cR, 0].mean()) - abs(N[cL, 0].mean() - N[cR, 0].mean())) * 10, 2)
        b = np.where(sel("ForeheadIn", "ForeheadMid", "ForeheadOut"))[0]
        if len(b): r["brow_rise_mm"] = round(float(np.percentile(P[b, up] - N[b, up], 90)) * 10, 2)
        out[tag] = r
    return out
if __name__ == "__main__":
    m = measure(sys.argv[1]); t = measure(sys.argv[2]) if len(sys.argv) > 2 else None
    print(json.dumps({"rig": m, "template": t}, indent=1))
