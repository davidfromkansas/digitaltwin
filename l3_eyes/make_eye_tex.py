"""David's eye colour map. Starts from the auto-fit eye map (iris fibre pattern, sclera, veins) and edits it to the capture:
 - iris recoloured to his measured colour (very dark brown): target median Lab passed in, pattern contrast kept in proportion
 - iris size unchanged: the map's 11.8 mm lies inside the capture's measurement spread (11.6 mm by edge, 12.2 mm by landmarks)
 - outer rim (beyond the sclera) darkened, see below
 - sclera veins and redness reduced: the capture shows a clean sclera at its resolution (inferred beyond that)
usage: make_eye_tex.py <out.png> [L a b] [vein_keep] [sclera_gain] [sclera_a_shift]"""
import cv2, numpy as np, sys
out = sys.argv[1]; tgt = np.array([float(v) for v in sys.argv[2:5]]) if len(sys.argv) > 4 else np.array([13.0, 9.0, 6.0]); keep = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5; sg = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0; sa = float(sys.argv[7]) if len(sys.argv) > 7 else -2.0
E = cv2.imread('export/David_DCC_v4/David/Maps/Eyes_Color.png').astype(np.float32) / 255; S = E.shape[0]
yy, xx = np.mgrid[:S, :S]; rr = np.hypot(xx - S / 2, yy - S / 2) / S
lab = cv2.cvtColor(E, cv2.COLOR_BGR2Lab)
iris = np.clip((0.158 - rr) / 0.012, 0, 1); pupil = np.clip((0.047 - rr) / 0.006, 0, 1); im = iris * (1 - pupil)       # iris incl. the dark limbal ring, excl. pupil
med = np.median(lab[(rr > 0.06) & (rr < 0.13)], 0)
new = lab.copy(); new[..., 0] = lab[..., 0] * (tgt[0] / med[0]); new[..., 1] = tgt[1] + (lab[..., 1] - med[1]) * 0.6; new[..., 2] = tgt[2] + (lab[..., 2] - med[2]) * 0.6
lab = lab * (1 - im[..., None]) + new * im[..., None]
# sclera: pull each texel towards the local (blurred) sclera colour to thin the veins, and reduce redness of the visible part
sc = np.clip((rr - 0.165) / 0.01, 0, 1) * np.clip((0.36 - rr) / 0.06, 0, 1)
bl = cv2.GaussianBlur(lab, (0, 0), 25); lab = lab * (1 - sc[..., None] * (1 - keep)) + bl * (sc[..., None] * (1 - keep))
lab[..., 1] += sc * sa; lab[..., 0] *= 1 - sc * (1 - sg)
# periphery: the auto-fit map turns bright pink beyond the sclera; it shows at the inner corner where the capture has a dark red-brown corner. Blended to a darker, slightly red sclera tone
pm = np.clip((rr - 0.27) / 0.06, 0, 1); pc = np.median(lab[(rr > 0.18) & (rr < 0.26)], 0) * [0.6, 1, 1] + [0, 6, 2]; lab = lab * (1 - pm[..., None]) + pc * pm[..., None]
cv2.imwrite(out, np.clip(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_Lab2BGR) * 255, 0, 255).astype(np.uint8))
print('iris median Lab', np.median(lab[(rr > 0.06) & (rr < 0.13)], 0).round(1), 'sclera', np.median(lab[(rr > 0.18) & (rr < 0.28)], 0).round(1))
