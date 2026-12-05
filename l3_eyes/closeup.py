"""Eye close-up sheet: per view, capture (top) and render (below), both eyes, 4x. usage: closeup.py <render_dir> <out.jpg> [views...]"""
import cv2, numpy as np, sys
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm, face_metrics as fm
o = []
for k in [int(x) for x in sys.argv[3:]] or [408, 440]:
    c = cv2.imread(f'{cm.D}/video_{k:06d}.jpg'); r = cv2.imread(f'{sys.argv[1]}/view_{k}.png'); r = cv2.resize(r, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_AREA); P = fm.detect_landmarks(c)
    x0 = max(int(P[[33, 263], 0].min() - 25), 0); y = int(P[[33, 263], 1].mean()); o += [cv2.resize(im[y - 45:y + 40, x0:x0 + 300], (1200, 340), interpolation=cv2.INTER_CUBIC) for im in (c, r)]
cv2.imwrite(sys.argv[2], np.vstack(o))
