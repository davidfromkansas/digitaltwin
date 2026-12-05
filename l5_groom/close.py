"""close-up strip of the hair from the review renders: his right, his left, back. usage: close.py <render_dir> <out.jpg>"""
import cv2, numpy as np, sys
o = []
for k in (902, 901, 903):
    r = cv2.imread(f'{sys.argv[1]}/view_{k}.png', cv2.IMREAD_UNCHANGED); al = r[..., 3:].astype(np.float32) / 255; r = (r[..., :3] * al).astype(np.uint8); H, W = r.shape[:2]; o.append(r[int(H * 0.27):int(H * 0.60), int(W * 0.15):int(W * 0.85)])
cv2.imwrite(sys.argv[2], np.hstack(o))
