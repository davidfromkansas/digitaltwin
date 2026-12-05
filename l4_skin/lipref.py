"""Lip colour relative to the cheeks (Lab difference): front photo and frontal capture frames vs a texture. usage: lipref.py <texture>..."""
import cv2, numpy as np, sys
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
def meas(im):
    P = detect_landmarks(im); sc = np.linalg.norm(P[33] - P[263]); rad = max(2, int(sc * 0.035))
    def md(p, rr=rad): x, y = int(p[0]), int(p[1]); return cm.lab(np.median(im[y - rr:y + rr + 1, x - rr:x + rr + 1].reshape(-1, 3).astype(np.float32), 0))[0]
    ck = (md(P[205], rad * 2) + md(P[425], rad * 2)) / 2
    return np.round(md((P[14] + P[17]) / 2) - ck, 1), np.round(md((P[0] + P[13]) / 2) - ck, 1)
def tex(T):
    S = T.shape[0]; bx = lambda a, b, c, d: cm.lab(np.median(T[int(c * S):int(d * S), int(a * S):int(b * S)].reshape(-1, 3).astype(np.float32), 0))[0]
    ck = (bx(.30, .38, .40, .50) + bx(.62, .70, .40, .50)) / 2; return np.round(bx(.46, .54, .592, .612) - ck, 1), np.round(bx(.46, .54, .558, .572) - ck, 1)
if __name__ == "__main__":
    print('photo lower, upper lip - cheek Lab', meas(cv2.imread('refs/photos/front.jpg')))
    for k in (408, 400, 416): print('capture', k, meas(cv2.imread(f"{cm.D}/video_{k:06d}.jpg")))
    for f in sys.argv[1:]: print(f, tex(cv2.imread(f)))
