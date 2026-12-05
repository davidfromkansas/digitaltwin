"""Compose the full head base colour: capture projection where it shows skin, the auto-fit MetaHuman skin map elsewhere, tone-matched to the capture and feathered.
usage: compose.py <blend_prefix> <out_prefix>"""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
cap = cv2.imread(src + "_color.png").astype(np.float32); w = cv2.imread(src + "_mask.png", 0).astype(np.float32) / 255; S = cap.shape[0]
mh = cv2.resize(cv2.imread("export/David_DCC_v4/David/Maps/Head_Basecolor.png"), (S, S), interpolation=cv2.INTER_AREA).astype(np.float32)
# the auto-fit map carries generic moles/freckles that are not David's: small dark spots are inpainted away
_gm = cv2.cvtColor(mh.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); _sp = (cv2.medianBlur(_gm.astype(np.uint8), 41).astype(np.float32) - _gm) > 14
_n, _l, _s, _ = cv2.connectedComponentsWithStats(_sp.astype(np.uint8), 8); _ok = np.zeros(_n, bool); _ok[1:] = _s[1:, cv2.CC_STAT_AREA] < 500 * (S / 2048) ** 2; _sp = _ok[_l]
_yy, _xx = np.mgrid[:S, :S]; _sp &= ~((_xx > 0.3 * S) & (_xx < 0.7 * S) & (_yy > 0.25 * S) & (_yy < 0.60 * S))   # not the eyes/nostrils/mouth, which the capture covers anyway
mh = cv2.inpaint(mh.astype(np.uint8), cv2.dilate(_sp.astype(np.uint8), np.ones((7, 7), np.uint8)), 7, cv2.INPAINT_TELEA).astype(np.float32); print("generic spots removed", int(_ok.sum()))
hsv = cv2.cvtColor(cap.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); lum = cap.mean(2); cov = (w > 0.5) & (lum > 3)   # (a few texels are flagged covered but hold no colour)
# reference skin luminance: smooth local median-ish over covered texels
def nblur(I, M, s):
    M = M.astype(np.float32); return cv2.GaussianBlur(I * (M[..., None] if I.ndim == 3 else M), (0, 0), s) / np.maximum(cv2.GaussianBlur(M, (0, 0), s), 1e-4)[..., None] if I.ndim == 3 else cv2.GaussianBlur(I * M, (0, 0), s) / np.maximum(cv2.GaussianBlur(M, (0, 0), s), 1e-4)
yy, xx = np.mgrid[:S, :S]
skin0 = cov & (lum > 60) & ~((hsv[..., 1] > 212) & (hsv[..., 0] >= 12))
ref = nblur(lum, skin0, 60)
shirt = cov & (hsv[..., 1] > 212) & (hsv[..., 0] >= 12) & (hsv[..., 0] < 35)
shirt = cv2.morphologyEx(shirt.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0
dark = cov & (lum < 0.62 * ref)
# hair = large dark components touching the uncovered region (brows/nostrils/lash lines are interior or small and are kept)
nc, lab, stats, _ = cv2.connectedComponentsWithStats(dark.astype(np.uint8), 8); edge = cv2.dilate((~cov).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; hair = np.zeros_like(dark)
for i in range(1, nc):
    cx_, cy_ = stats[i, 0] + stats[i, 2] / 2, stats[i, 1] + stats[i, 3] / 2
    if stats[i, cv2.CC_STAT_AREA] > 15000 and (edge & (lab == i)).any() and not (0.35 * S < cx_ < 0.65 * S and 0.35 * S < cy_ < 0.7 * S): hair |= lab == i
# sideburn and hairline strands at the rim of the projected area: any dark texel close to the rim, outside the central face
_rim = cv2.dilate((~cov).astype(np.uint8), np.ones((141, 141), np.uint8)) > 0
hair |= dark & _rim & ~((xx > 0.33 * S) & (xx < 0.67 * S) & (yy > 0.28 * S)) & (yy < 0.60 * S)
# ears: capture sees them at grazing angles with hair and glare over them -> not trusted
ears = cov & ((xx < 0.19 * S) | (xx > 0.81 * S)) & (yy < 0.62 * S)
bad = cv2.dilate((shirt | hair | ears).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
shirt_rows = np.nonzero(shirt.sum(1) > 300)[0]
bad |= yy > 0.67 * S   # neck island: in the jaw's shadow and partly under the shirt -> filled, not projected
good = cov & ~bad; good = cv2.erode(good.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
# tone-match the MetaHuman map to the capture: smooth per-channel gain measured where both exist, extended outwards
g = nblur(cap, good, 80) / np.maximum(nblur(mh, good, 80), 1); far = cv2.GaussianBlur(good.astype(np.float32), (0, 0), 80) < 0.02
gmed = np.array([np.median((cap[..., c][good]) / np.maximum(mh[..., c][good], 1)) for c in range(3)]); g[far] = gmed
g = cv2.GaussianBlur(g, (0, 0), 40)
# local gain carries colour only; brightness uses one global gain so the capture's lighting gradient is not copied into the fill
g = np.broadcast_to(gmed, g.shape)   # one global tint: a local tint copies the capture's coloured light (orange shirt bounce on the chin) into the fill
fill = np.clip(mh * g, 0, 255)
# lips: the closed mouth hides most of the lip surface, so it comes from the map - whose lip colour is generic. Shift the map's lips so that
# lip-minus-cheek colour equals David's (mean of front photo and frontal capture frames, measured by lipref.py), upper and lower lip separately.
_lab = cv2.cvtColor((fill / 255).astype(np.float32), cv2.COLOR_BGR2Lab); _ck = np.median(_lab[int(.40 * S):int(.50 * S), int(.30 * S):int(.38 * S)].reshape(-1, 3), 0)
lipm = ((_lab[..., 1] - _ck[1]) > 5) & (xx > .38 * S) & (xx < .62 * S) & (yy > .535 * S) & (yy < .645 * S)
lipm = cv2.morphologyEx(lipm.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); lipm = cv2.GaussianBlur(cv2.erode(lipm, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 6)
_up = np.clip((.585 - yy / S) / .012 + .5, 0, 1)   # 1 on the upper lip, 0 on the lower
for _w, _t in ((_up, (-19.6, 6.2, -3.7)), (1 - _up, (-14.6, 10.4, -5.5))):
    _cur = np.median(_lab[(lipm > 0.8) & (_w > 0.9)], 0) - _ck; _lab += (lipm * _w)[..., None] * (np.array(_t) - _cur)
fill = np.clip(cv2.cvtColor(_lab, cv2.COLOR_Lab2BGR) * 255, 0, 255)
# de-light: the capture has a shadowed jaw/neck and brighter forehead. Pull the capture's low-frequency luminance towards the tone-matched map's, keep its colour and detail.
DL = float(sys.argv[3]) if len(sys.argv) > 3 else 0.7
# skin facing downwards (under the lip, chin underside, jaw) is lit by shadow and by light bouncing off the shirt, which smooth lighting cannot model:
# there the low frequencies are taken fully from the tone-matched map; detail stays from the capture.
_g = np.load("l4_skin/texel_geo_%d.npz" % S); nz = np.zeros((S, S), np.float32); nz[_g["ys"], _g["xs"]] = _g["N"][:, 2]; down = np.clip((-nz - 0.05) / 0.3, 0, 1); down = np.maximum(down, np.clip((yy / S - 0.57) / 0.04, 0, 1)); down = cv2.GaussianBlur(down * down * (3 - 2 * down), (0, 0), 12)
DLm = (DL + (1 - DL) * down)[..., None]
sh = nblur(cap, good, 45) / np.maximum(nblur(fill, good, 45), 1); sh = np.clip(sh, 0.4, 2.0) ** DLm; cap = np.clip(cap / sh, 0, 255)
# second, finer pass on the downward/lower-face zone only: the shirt's orange bounce on the chin is smaller than the first pass's scale
sh = nblur(cap, good, 15) / np.maximum(nblur(fill, good, 15), 1); sh = np.clip(sh, 0.6, 1.6) ** down[..., None]; cap = np.clip(cap / sh, 0, 255)
# (the dark zone around each eye slit is not a defect: the auto-fit map is equally dark there, it is the lid surface folded inside the eye opening)
# cheeks: shadow in the cheek hollows and beside the nose folds is cast shadow, which lighting-by-surface-direction cannot remove; it shows as blotches
# once relit. On both cheeks the brightness variation between ~8 and ~60 texels is reduced by 70% (finer detail and overall tone are kept).
# This also flattens any real blotchy pigmentation of that size on the cheeks - the capture cannot tell the two apart.
def _ell(cx, cy, rx, ry, f=0.5):
    d = np.sqrt(((xx / S - cx) / rx) ** 2 + ((yy / S - cy) / ry) ** 2); m = np.clip((1 - d) / f, 0, 1); return m * m * (3 - 2 * m)
_z = np.clip(_ell(.30, .45, .13, .13) + _ell(.70, .45, .13, .13), 0, 1); _L = cap.mean(2); _b8 = nblur(_L, cov, 8); _band = _b8 - nblur(_L, cov, 60)
cap = np.clip(cap * ((_b8 - 0.7 * _z * _band) / np.maximum(_b8, 1))[..., None], 0, 255)
# local repairs. Places where the capture holds shadow or coloured light at a scale too small for the smooth de-lighting:
#  the strip under the lower lip (shirt bounce), the nostril wings (seen only at grazing angles -> colour fringes).
# There the capture's colour below scale `s` is replaced by the tone-matched map's; finer detail stays from the capture.
def ell(cx, cy, rx, ry, f=0.35):
    d = np.sqrt(((xx / S - cx) / rx) ** 2 + ((yy / S - cy) / ry) ** 2); m = np.clip((1 - d) / f, 0, 1); return m * m * (3 - 2 * m)
REP = [(ell(.5, .625, .10, .013, .5), 2, 1.0),   # (also crossed by a sliver of the mouth line, hence the small scale)
                                               # under the lower lip
       (ell(.418, .485, .022, .032) + ell(.588, .492, .022, .032), 5, 1.0)]          # nostril wings
for m_, s_, k_ in REP:
    m_ = (np.clip(m_, 0, 1) * k_)[..., None]; lo_c = nblur(cap, cov, s_); lo_f = cv2.GaussianBlur(fill, (0, 0), s_); cap = cap + m_ * (lo_f - lo_c)
cap = np.clip(cap, 0, 255)
a = np.clip(cv2.distanceTransform(good.astype(np.uint8), cv2.DIST_L2, 5) / 60.0, 0, 1); a = a * a * (3 - 2 * a)
# the side rims of the projected area (in front of the ears and sideburns) are seen at grazing angles and sit in the hair's and ears' shadow: faded out towards the sides
_sd = np.clip((.27 - np.abs(xx / S - .5)) / .07, 0, 1); a = (a * _sd * _sd * (3 - 2 * _sd))[..., None]
# rims of small coverage holes (slivers along the mouth line) carry mixed colours: pure fill there
_n, _l, _s, _ = cv2.connectedComponentsWithStats((~cov).astype(np.uint8), 8); _sm = np.zeros(_n, bool); _sm[1:] = _s[1:, cv2.CC_STAT_AREA] < 3000 * (S / 2048) ** 2
_h = cv2.GaussianBlur(cv2.dilate(_sm[_l].astype(np.uint8), np.ones((17, 17), np.uint8)).astype(np.float32), (0, 0), 4)[..., None]; a = a * (1 - _h)
res = cap * a + fill * (1 - a)
# chin: in the capture the chin is lit by orange light bounced off his shirt, which leaves it yellower than the cheeks. The front photo (grey shirt) is the only
# reference without that bounce: there the chin is (-4.7, -3.0) in a*, b* relative to the cheeks. The chin zone's chroma is shifted to that offset, lips excluded.
_lab = cv2.cvtColor((np.clip(res, 0, 255) / 255).astype(np.float32), cv2.COLOR_BGR2Lab); _bm = lambda x0, x1, y0, y1: np.median(_lab[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S)].reshape(-1, 3), 0)
_dc = _bm(.44, .56, .62, .66) - (_bm(.30, .38, .40, .50) + _bm(.62, .70, .40, .50)) / 2; _cz = _ell(.5, .66, .17, .075, 0.6) * (1 - np.clip(lipm * 1.5, 0, 1))
_lab[..., 1] += _cz * (-4.7 - _dc[1]); _lab[..., 2] += _cz * (-3.0 - _dc[2]); res = np.clip(cv2.cvtColor(_lab, cv2.COLOR_Lab2BGR) * 255, 0, 255)
cv2.imwrite(out + "_color.png", np.clip(res, 0, 255).astype(np.uint8)); cv2.imwrite(out + "_src.png", (a[..., 0] * 255).astype(np.uint8))
dbg = cap.copy(); dbg[hair] = (255, 0, 0); dbg[shirt] = (0, 255, 0); dbg[ears] = (0, 0, 255); dbg[~cov] = 30
cv2.imwrite(out + "_sheet.jpg", cv2.resize(np.hstack([dbg, res]), None, fx=0.5, fy=0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
print("shading range removed", round(float(sh[good].min()), 2), round(float(sh[good].max()), 2)); print("capture share of texture", round(float(a.mean()), 3), "gain", np.round(gmed, 2))
