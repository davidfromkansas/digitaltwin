"""Skin tone of the Unreal front shot (forehead, both cheeks) in Lab; the approved skin texture there is about L 57, a 21, b 18."""
import cv2, numpy as np
u = cv2.imread('export/take6_groom/ue_front.png')[:, :, :3]; H, W = u.shape[:2]
for nm, fy, fx in (('forehead', 0.42, 0.5), ('cheek_img_left', 0.62, 0.33), ('cheek_img_right', 0.62, 0.67)):
    p = u[int(fy * H) - 15:int(fy * H) + 15, int(fx * W) - 15:int(fx * W) + 15].reshape(-1, 3).mean(0); print(nm, (cv2.cvtColor(np.uint8([[p]]), cv2.COLOR_BGR2LAB)[0, 0].astype(float) * [100 / 255, 1, 1] - [0, 128, 128]).round(1))
