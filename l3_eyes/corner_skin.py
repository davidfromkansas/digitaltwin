"""Inner eye corners: the base skin texture paints the pocket by the nose a saturated wet pink over a wide area. Pull it toward the surrounding skin tone, leaving a small muted pink notch.
in: l5_groom/skin_groom.png  out: l5_groom/skin_groom_eye.png (groom_ue_skin.py uses it when present). KEEP = share of the original pink kept at the centre."""
import os, json, numpy as np, cv2
KEEP = float(os.environ.get("PINK_KEEP", 0.35)); RAD = float(os.environ.get("PINK_RAD", 0.006))
g = np.load("l4_skin/head_uv.npz", allow_pickle=True); V, T, UV, M = g["V"].astype(float), g["T"], g["UV"], g["M"]
im = cv2.imread("l5_groom/skin_groom.png"); H, W = im.shape[:2]; lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; E = c_(np.load("l3_eyes/dna_fit54t_neutral.npz")["P_eyeEdge_lod0_mesh"].astype(float))
F = np.where(M == 0)[0]; C = V[T[F]].mean(1); px = lambda uv: np.c_[uv[:, 0] * W, (1 - uv[:, 1]) * H]; mask = np.zeros((H, W), np.float32); ring = np.zeros((H, W), np.uint8); rep = {}
for sg in (-1, 1):
    e = E[np.sign(E[:, 0]) == sg]; k = e[np.argmin(np.abs(e[:, 0]))]; d = np.linalg.norm(C - k, axis=1)      # inner canthus = nose-side end of the tear-line mesh
    for f in F[d < RAD]: cv2.fillConvexPoly(mask, px(UV[f]).astype(np.int32), 1.0)
    for f in F[(d > RAD * 1.6) & (d < RAD * 2.6) & (C[:, 2] < k[2])]: cv2.fillConvexPoly(ring, px(UV[f]).astype(np.int32), 255)      # reference skin: below the corner, clear of lashes and brow
    rep[sg] = dict(canthus=[round(float(v), 4) for v in k], faces=int((d < RAD).sum()))
a0 = lab[..., 1]; skin = np.median(lab[ring > 0], axis=0); pink = np.clip((a0 - skin[1]) / 8.0, 0, 1)      # only pixels pinker than the skin are changed
s = max(3, int(W / 400)) | 1; m = cv2.GaussianBlur(mask, (0, 0), s) * np.maximum(cv2.GaussianBlur(pink, (0, 0), s / 2), float(os.environ.get('PINK_FLOOR', 0.6))) * (1 - KEEP); m = m[..., None]
out = lab * (1 - m) + (skin[None, None] * [1.0, 1.0, 1.0] - [6, -3, 0]) * m      # target: skin tone, a little darker and a touch pinker than the cheek (it is a shaded pocket)
cv2.imwrite("l5_groom/skin_groom_eye.png", cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR))
rep["skin_lab"] = [round(float(v), 1) for v in skin]; rep["changed_px"] = int((m > 0.1).sum()); rep["a_before_after"] = [round(float(lab[..., 1][m[..., 0] > 0.3].mean()), 1), round(float(out[..., 1][m[..., 0] > 0.3].mean()), 1)] if (m > 0.3).any() else None; ys, xs = np.where(mask > 0); rep["bbox"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]; rep["m_max"] = round(float(m.max()), 2); rep["a_in_mask"] = round(float(a0[mask > 0].mean()), 1); rep["L_in_mask"] = round(float(lab[..., 0][mask > 0].mean()), 1)
print(json.dumps(rep))
