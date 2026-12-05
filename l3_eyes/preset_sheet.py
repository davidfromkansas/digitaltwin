"""Sheet of all rendered preset MetaHuman faces (export/mh_presets/<name>_face.png) -> export/mh_presets/_faces.jpg; names in argv are outlined."""
import cv2, glob, os, sys, numpy as np
G = 'export/mh_presets/'; fs = sorted(glob.glob(G + '*_face.png')); S = 400; n = 6; rows = []; mark = set(sys.argv[1:])
T = [np.zeros((S, S, 3), np.uint8) for _ in range(-(-len(fs) // n) * n)]
for i, f in enumerate(fs):
    nm = os.path.basename(f)[:-9]; im = cv2.resize(cv2.imread(f), (S, S), interpolation=cv2.INTER_AREA); cv2.rectangle(im, (0, 0), (S, 34), (0, 0, 0), -1); cv2.putText(im, nm, (8, 25), cv2.FONT_HERSHEY_SIMPLEX, .8, (255, 255, 255), 2, cv2.LINE_AA)
    if nm in mark: cv2.rectangle(im, (3, 3), (S - 4, S - 4), (0, 220, 255), 6)
    T[i] = im
cv2.imwrite(G + '_faces.jpg', np.vstack([np.hstack(T[r:r + n]) for r in range(0, len(T), n)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
