"""David's iris, authored (not a library iris): very dark warm brown, fine radial fibres, a collarette with crypts round the pupil, darker limbus.
Layout follows his iris reference photo (attachments/.../IMG_5547.jpeg).  -> l3_eyes/david_iris.png (basecolour), david_iris_n.png (normal)
usage: python l3_eyes/iris_gen.py [brightness=1.0] [pupil_r=0.0]"""
import cv2, numpy as np, sys
a = sys.argv; BR = float(a[1]) if len(a) > 1 else 1.0; PR = float(a[2]) if len(a) > 2 else 0.0
S = 2048; rng = np.random.default_rng(7); y, x = np.mgrid[0:S, 0:S]; u, v = (x + .5) / S * 2 - 1, (y + .5) / S * 2 - 1
r = np.hypot(u, v); th = np.arctan2(v, u)
ss = lambda t, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
def polar(nth, nr, blur=0):          # periodic noise in (theta, r), sampled in the disc
    g = rng.random((nr, nth)).astype(np.float32)
    if blur: g = cv2.GaussianBlur(np.tile(g, (1, 3)), (0, 0), blur)[:, nth:2 * nth]
    return cv2.remap(g, (((th + np.pi) / (2 * np.pi)) * nth % nth).astype(np.float32), np.clip(r * nr, 0, nr - 1).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
wave = (polar(48, 6, 1.5) - .5) * .5 + (polar(160, 14, 1.2) - .5) * .12                                 # fibres wander a little sideways
th0 = th; th = th + wave * ss(r, .2, .9)
fine = polar(1400, 22, .5); mid = polar(420, 14, .7); coarse = polar(90, 7, 1.2); th = th0
fib = .7 * (fine - fine.mean()) / fine.std() + .35 * (mid - mid.mean()) / mid.std() + .25 * (coarse - coarse.mean()) / coarse.std()
col_r = .36 + .07 * (polar(22, 2, 1.2) - .5) * 2                      # irregular collarette radius
inner = 1 - ss(r, col_r - .03, col_r + .03)                           # pupillary zone
cr = polar(150, 5, .7); crypt = ss(cr, .52, .6) * ss(r, .2, .25) * (1 - ss(r, col_r, col_r + .12))   # crypts: dark lozenges inside the collarette
ridge = np.exp(-((r - col_r) / .025) ** 2)                            # collarette crest, slightly lighter
h = .42 + .38 * (fib - .5 * np.abs(fib)) * (0.7 + 0.5 * inner) + .22 * ridge * (.5 + coarse) - .5 * crypt - .16 * inner + .1 * (polar(9, 3, 1.5) - .5)
lim = ss(r, .72, .98); h = h * (1 - .85 * lim)                        # limbus darkens
h = np.clip(h, 0, 1)
dark, mid_c, lite = np.array([.030, .013, .005]), np.array([.085, .036, .012]), np.array([.33, .15, .05])     # linear RGB
t = h[..., None]; c = np.where(t < .5, dark + (mid_c - dark) * t * 2, mid_c + (lite - mid_c) * (t - .5) * 2) * BR
if PR > 0: c = c * ss(r, PR - .015, PR + .02)[..., None]
c = c * (1 - ss(r, .97, 1.0))[..., None]
cv2.imwrite("l3_eyes/david_iris.png", (np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)[..., ::-1])
hb = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.2); gx, gy = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)
n = np.dstack([-gx * 6, -gy * 6, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
cv2.imwrite("l3_eyes/david_iris_n.png", ((n * .5 + .5) * 255 + .5).astype(np.uint8)[..., ::-1])
