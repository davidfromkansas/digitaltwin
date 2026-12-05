"""Second, wider pull of the scalp shading toward a neutral dark (after scalp_neutral.py and brow_clean.py): the skin between the hairline hairs is shaded by the hair above and read as a
saturated red band; scalp_neutral only touches texels in proportion to their own darkening, which is small in the feathered edge. Weight: blurred scalp darkening, capped. Warm grey, not cool
(a cool grey read blue on the bare fade skin under the sky light). usage: scalp_band.py [cap=0.55]  reads l5_groom/skin_groom_p100.png, writes l5_groom/skin_groom.png"""
import sys, cv2, numpy as np
CAP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.55
cur = cv2.imread('l5_groom/skin_groom_p100.png').astype(np.float32); im = cv2.imread('l5_groom/skin_groom_prehue.png').astype(np.float32); base = cv2.imread('l5_groom/skin_brows.png').astype(np.float32)
d = np.clip(1 - im.mean(2) / np.maximum(base.mean(2), 1), 0, 1); w = cv2.GaussianBlur(np.clip(d * 8, 0, CAP), (0, 0), 5)[..., None]
neutral = cur.mean(2, keepdims=True) * np.array([0.90, 1.0, 1.10], np.float32)      # BGR: warm grey-brown
cv2.imwrite('l5_groom/skin_groom.png', np.clip(cur + (neutral - cur) * w, 0, 255).astype(np.uint8)); print('texels', int((w > 0.3).sum()))
