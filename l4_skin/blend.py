"""Blend the per-view colour samples into one skin texture.
low frequencies: highlight-rejecting weighted mean over views (drops each texel's brightest samples, which are view-dependent shine);
high frequencies: from the single best-facing view per texel, so pores/hairs are not averaged away.
usage: blend.py <out_prefix> [S=2048] [trim=0.35] [sigma=5] [stack.npz]"""
import sys, cv2, numpy as np
out = sys.argv[1]; S = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; trim = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35; sg = float(sys.argv[4]) if len(sys.argv) > 4 else 5
g = np.load("l4_skin/texel_geo_%d.npz" % S); st = np.load(sys.argv[5] if len(sys.argv) > 5 else "l4_skin/stack_%d.npz" % S); idx, C, Wt = st["idx"], st["C"], st["W"].astype(np.float32)
ys, xs = g["ys"][idx], g["xs"][idx]; n, nv = Wt.shape
# per-view gain: equalise each view's mean luminance to the all-view weighted mean over the texels it sees (auto-exposure drift)
L = C.astype(np.float32).mean(2); m0 = (L * Wt).sum(1) / np.maximum(Wt.sum(1), 1e-6); gain = np.ones(nv)
for j in range(nv):
    k = Wt[:, j] > 0.3
    if k.sum() > 1000: gain[j] = np.median(m0[k]) / max(np.median(L[k, j]), 1)
print("view gains", np.round(gain.min(), 3), np.round(gain.max(), 3))
L = L * gain[None]
# highlight rejection: per texel drop samples above the weighted (1-trim) luminance quantile
o = np.argsort(np.where(Wt > 0, L, 1e9), 1); Ws = np.take_along_axis(Wt, o, 1); cw = np.cumsum(Ws, 1); tot = cw[:, -1:]; keep_s = (cw - Ws) < (1 - trim) * tot
keep = np.zeros_like(keep_s); np.put_along_axis(keep, o, keep_s, 1); W2 = Wt * keep
base = (C.astype(np.float32) * gain[None, :, None] * W2[:, :, None]).sum(1) / np.maximum(W2.sum(1), 1e-6)[:, None]
wsum = Wt.sum(1)
# detail source: each texel's single best-facing view, with the view choice feathered over a few texels in UV space so the switch between views leaves no seam.
# (a per-texel soft mix of several views blurs pores, because the views are never registered to better than a pixel or so)
bj = Wt.argmax(1); best = np.zeros((n, 3), np.float32); bw_ = np.zeros(n, np.float32); lab_ = np.full((S, S), -1, np.int32); lab_[ys, xs] = bj
for j in range(nv):
    f = cv2.GaussianBlur((lab_ == j).astype(np.float32), (0, 0), 4)[ys, xs] * (Wt[:, j] > 0.05)
    if f.max() <= 0: continue
    best += C[:, j].astype(np.float32) * gain[j] * f[:, None]; bw_ += f
best /= np.maximum(bw_, 1e-6)[:, None]
def img(v, ch=3):
    o_ = np.zeros((S, S, ch), np.float32); o_[ys, xs] = v.reshape(n, ch); return o_
B, D, Mk = img(base), img(best), img((wsum > 0.05).astype(np.float32), 1)[:, :, 0]
def nblur(I, s):
    return cv2.GaussianBlur(I * Mk[:, :, None], (0, 0), s) / np.maximum(cv2.GaussianBlur(Mk, (0, 0), s), 1e-4)[:, :, None]
# where the single best view disagrees strongly with the robust multi-view colour (it caught the mouth line or an occluder there), its detail is dropped
_dv = np.abs(np.log(np.maximum(D.mean(2), 1) / np.maximum(B.mean(2), 1))); _k = cv2.GaussianBlur(np.clip((_dv - 0.25) / 0.15, 0, 1), (0, 0), 2)[..., None]; D = D * (1 - _k) + B * _k
final = nblur(B, sg) + (D - nblur(D, sg)); final[Mk < 0.5] = 0
cv2.imwrite(out + "_color.png", np.clip(final, 0, 255).astype(np.uint8)); cv2.imwrite(out + "_base.png", np.clip(B, 0, 255).astype(np.uint8)); cv2.imwrite(out + "_mask.png", (img(np.clip(wsum, 0, 1), 1)[:, :, 0] * 255).astype(np.uint8))
