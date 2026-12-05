"""capture frame (top) vs textured render (bottom) for the eval views. usage: sheet.py <render_dir> <out.jpg>"""
import sys, json, cv2, numpy as np
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames"
top, bot = [], []
for k in json.load(open("l4_skin/eval_views.json")):
    v = cv2.imread(f"{D}/video_{int(k):06d}.jpg"); r = cv2.imread(f"{sys.argv[1]}/view_{k}.png", cv2.IMREAD_UNCHANGED); a = r[:, :, 3:] / 255.0
    top.append(v[330:1130]); bot.append((r[:, :, :3] * a + 40 * (1 - a)).astype(np.uint8)[330:1130])
cv2.imwrite(sys.argv[2], cv2.resize(np.vstack([np.hstack(top), np.hstack(bot)]), None, fx=0.55, fy=0.55), [cv2.IMWRITE_JPEG_QUALITY, 88])
