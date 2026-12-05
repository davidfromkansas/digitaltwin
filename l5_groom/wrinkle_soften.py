"""Soften Kelvin's authored brows-down wrinkle on the nose bridge for the Kelvin-base copies: scale the animated delta maps (normal wm2, colour cm2; neutral = mid grey) toward neutral
inside a soft ellipse over the bridge and inner eye corners. David's skin is smooth there; the full-strength fold read as a pale line across the bridge with puckered corners.
usage: wrinkle_soften.py in.png out.png [keep 0..1]"""
import numpy as np, cv2, sys
a = cv2.imread(sys.argv[1], -1); K = float(sys.argv[3]) if len(sys.argv) > 3 else .25; H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x / W - .5) / .2, (y / H - .355) / float(sys.argv[4] if len(sys.argv) > 4 else .11))
m = 1 - np.clip((r - .75) / .25, 0, 1) ** 2 * (3 - 2 * np.clip((r - .75) / .25, 0, 1)); o = a.astype(np.float32); nt = np.median(o[..., :3].reshape(-1, 3), axis=0)
o[..., :3] = nt + (o[..., :3] - nt) * (1 - (1 - K) * m[..., None]); cv2.imwrite(sys.argv[2], np.clip(o, 0, 255).round().astype(np.uint8)); print('neutral', nt, 'px', int((m > .5).sum()))
