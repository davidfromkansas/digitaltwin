"""Post-pass on the eye colour map (after make_eye_tex.py), three capture-driven edits by radius from the map centre:
 - pupil lifted to the iris's darkness (in the capture pupil and iris are equally dark; a pure black pupil reads as a hole),
 - the pale ring just outside the iris (r 0.158-0.17, brighter than the eye white beside it) levelled to the eye white at r 0.17-0.19,
 - the periphery (r > PR) darkened and desaturated toward the corner colour, since the red outer part of the generic map shows as pink tissue in the eye corners.
usage: eye_tex_post.py <in.png> <out.png> [pupil_L=7] [PR=0.24] [periph_L=16] [periph_a=7]"""
import cv2, numpy as np, sys
a = sys.argv; pl, PR, eL, ea = (float(a[i]) if len(a) > i else dflt for i, dflt in ((3, 7), (4, 0.24), (5, 16), (6, 7)))
im = cv2.imread(a[1]); h, w = im.shape[:2]; lab = cv2.cvtColor((im / 255).astype(np.float32), cv2.COLOR_BGR2Lab); yy, xx = np.mgrid[:h, :w]; rr = np.hypot((xx - w / 2) / w, (yy - h / 2) / h)
ir = np.median(lab[(rr > 0.06) & (rr < 0.13)], 0); pu = np.clip((0.05 - rr) / 0.008, 0, 1)[..., None]; lab = lab * (1 - pu) + np.array([pl, ir[1], ir[2]], np.float32) * pu
ref = np.median(lab[(rr > 0.172) & (rr < 0.19), 0]); ring = np.clip((rr - 0.156) / 0.004, 0, 1) * np.clip((0.176 - rr) / 0.004, 0, 1); lab[..., 0] = np.where(lab[..., 0] > ref, lab[..., 0] * (1 - ring) + ref * ring, lab[..., 0])
pe = np.clip((rr - PR) / 0.06, 0, 1)[..., None]; lab = lab * (1 - pe) + np.array([eL, ea, 4], np.float32) * pe
cv2.imwrite(a[2], np.clip(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_Lab2BGR) * 255, 0, 255).astype(np.uint8))
for lo, hi in ((0, .047), (.06, .13), (.158, .17), (.17, .19), (.19, .24), (.3, .5)): print(lo, hi, np.median(lab[(rr >= lo) & (rr < hi)], 0).round(1))
