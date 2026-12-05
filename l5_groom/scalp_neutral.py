"""Scalp shading in the skin colour map, hue: the shading is skin colour multiplied darker, which is a dark red-brown and under skin scatter shows as a reddish band where it
thins out along the hairline and fade. Shaded texels are pulled toward a neutral cool dark (stubble seen through skin), in proportion to how much they were darkened.
usage: scalp_neutral.py [amount=1.0]   reads l5_groom/skin_groom_prehue.png (made from skin_groom.png on first run), writes l5_groom/skin_groom.png"""
import os, sys, shutil, numpy as np, cv2
A = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
if not os.path.exists('l5_groom/skin_groom_prehue.png'): shutil.copy('l5_groom/skin_groom.png', 'l5_groom/skin_groom_prehue.png')
im = cv2.imread('l5_groom/skin_groom_prehue.png').astype(np.float32); base = cv2.imread('l5_groom/skin_brows.png').astype(np.float32)
d = np.clip(1 - im.mean(2) / np.maximum(base.mean(2), 1), 0, 1); w = np.clip(d * 2.2 * A, 0, 0.9)[..., None] * (d > 0.03)[..., None]
neutral = im.mean(2, keepdims=True) * np.array([1.04, 1.0, 0.96], np.float32)      # BGR: slightly cool grey
cv2.imwrite('l5_groom/skin_groom.png', np.clip(im + (neutral - im) * w, 0, 255).astype(np.uint8)); print('texels', int((w[..., 0] > 0.05).sum()))
