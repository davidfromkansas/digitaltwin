"""Mean skin colour (Lab) and highlight share in fixed face patches of two face-distance renders. usage: skin_cmp.py a.png b.png"""
import cv2, numpy as np, sys
P = dict(forehead=(250, 330, 420, 580), cheekL=(520, 600, 300, 380), cheekR=(520, 600, 620, 700), nose=(470, 540, 470, 530), chin=(770, 820, 440, 560))
for f in sys.argv[1:]:
    im = cv2.imread(f); lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2Lab); r = []
    for k, (a, b, c, d) in P.items(): q = lab[a:b, c:d].reshape(-1, 3); r.append(f"{k} L{q[:,0].mean():.0f} a{q[:,1].mean():.0f} b{q[:,2].mean():.0f} p99-p50 {np.percentile(q[:,0],99)-np.percentile(q[:,0],50):.0f}")
    print(f.split('/')[-1], ' | '.join(r))
