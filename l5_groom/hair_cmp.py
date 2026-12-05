"""Hair review sheet. Top row: the four photos (front, his left profile, his right profile, back). Bottom row: renders from four cameras 0.75 m from the head on the same sides
(views 900-903; the photo cameras are not calibrated, so framing only roughly matches). usage: hair_cmp.py <render_dir> <out.jpg>"""
import cv2, numpy as np, sys
h = 620; top = []; bot = []
for ph, k in (('front', 900), ('profile_left', 901), ('profile_right', 902), ('back', 903)):
    p = cv2.imread(f'refs/photos/{ph}.jpg'); top.append(cv2.resize(p, (int(p.shape[1] * h / p.shape[0]), h)))
    r = cv2.imread(f'{sys.argv[1]}/view_{k}.png', cv2.IMREAD_UNCHANGED); al = r[..., 3:].astype(np.float32) / 255; r = (r[..., :3] * al + np.array([170, 215, 235]) * (1 - al)).astype(np.uint8)
    H, W = r.shape[:2]; r = r[int(H * 0.2):int(H * 0.8)]; bot.append(cv2.resize(r, (top[-1].shape[1], h), interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(top), np.hstack(bot)]))
