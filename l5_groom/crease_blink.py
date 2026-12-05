"""Blink fade for the texture crease from crease_maps.py: MetaHuman's head material adds the wm1 "animated delta" normal map inside its blink mask as the rig's blink goes to 1
(material curves head_wm1_normal_head_wm1_blink_L/R). This writes the opposite of the crease groove into a copy of the built wm1 delta map, so the groove flattens as the lid closes.
usage: crease_blink.py tag wm1_in.png [gain] -> l5_groom/wm1_<tag>c.png"""
import numpy as np, cv2, sys
tag, WIN = sys.argv[1], sys.argv[2]; K = float(sys.argv[3]) if len(sys.argv) > 3 else 1.
w = cv2.imread(WIN, -1); d = np.load(f'l5_groom/crease_dn_{tag}.npy'); o = w.astype(np.float32); o[..., 2] -= K * d[..., 0] * 127.5; o[..., 1] -= K * d[..., 1] * 127.5
cv2.imwrite(f'l5_groom/wm1_{tag}c.png', np.clip(o, 0, 255).round().astype(np.uint8)); print('max delta', np.abs(d).max().round(3), 'px changed', int((np.abs(d).max(2) > .02).sum()))
