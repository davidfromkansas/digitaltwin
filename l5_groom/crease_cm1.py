"""Crease colour band that fades with the blink. usage: crease_cm1.py band_strength cm1_gain
Writes l5_groom/skin_zf.png (pass-145 colour map times the soft darker crease band from the last crease_maps.py run) and l5_groom/cm1_zf.png
(built CM1 animated colour delta plus the band's opposite, which the head material adds inside its blink mask as the lid closes)."""
import cv2, numpy as np, sys
S, K = float(sys.argv[1]), float(sys.argv[2])
x = cv2.imread('l5_groom/skin_groom_fit54x.png').astype(np.float32)      # colour map without any crease line
r = 1 - S * cv2.GaussianBlur(np.load('l5_groom/crease_band_fit54z.npy'), (0, 0), float(sys.argv[3]) if len(sys.argv) > 3 else 4)[..., None] * np.array([1., .95, .85], np.float32)
cv2.imwrite('l5_groom/skin_zf.png', np.clip(x * r, 0, 255).astype(np.uint8))
c = cv2.imread('l5_groom/_Basecolor_Animated_CM1.png', -1).astype(np.float32); d = cv2.resize(x * (1 - r), c.shape[1::-1], interpolation=cv2.INTER_AREA)
c[..., :3] += K * d; cv2.imwrite('l5_groom/cm1_zf.png', np.clip(c, 0, 255).round().astype(np.uint8)); print('band min', r.min().round(3), 'cm1 max add', (K * d).max().round(1))
