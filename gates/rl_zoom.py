"""Mouth close-ups (neutral + smile, front + 3/4) for several rl_render output dirs, stacked top to bottom."""
import sys, json, cv2, numpy as np
out = []
for D in sys.argv[2:]:
    j = json.load(open(D + "/_rl_files.json")); n = len(j["tags"]); row = []
    for t in ("neutral", "smile"):
        k = j["tags"].index(t)
        for r in range(2):
            im = cv2.imread(j["files"][r * n + k]); h, w = im.shape[:2]
            c = im[int(h * .42):int(h * .80), int(w * .15):int(w * .85)] if r == 0 else im[int(h * .42):int(h * .80), :int(w * .7)]
            row.append(cv2.resize(c, (420, int(420 * c.shape[0] / c.shape[1]))))
    hh = min(x.shape[0] for x in row); out.append(np.hstack([x[:hh] for x in row]))
cv2.imwrite(sys.argv[1], np.vstack(out))
