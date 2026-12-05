"""Unreal eye texture from David_Eyes_Ideal.png. The Ideal texture is white only in a ring around the iris, reaches that white over a 180 px grey ramp (a wide grey halo in Unreal), and its
"white" is a dim pink. Here: the iris is kept as is, the ramp to white is a narrow limbus, and the sclera is a warm white out to the edge of the texture, a little pinker towards the corners,
with the original vein detail kept faint. usage: eyes_ue.py [out.png]"""
import numpy as np, cv2, sys
def sstep(x, a_, b_): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
a = cv2.imread('l3_eyes/David_Eyes_Ideal.png').astype(np.float32); S = a.shape[0]; yy, xx = np.mgrid[:S, :S]; r = np.hypot(xx - S / 2, yy - S / 2) * 2048 / S
IRIS, LIMB = 280, 365; WHITE = np.array([176, 184, 194.]); CORNER = np.array([138, 148, 178.])
ring = (r > 400) & (r < 560); det = a - cv2.GaussianBlur(a, (0, 0), 14); det[~((r > 330) & (r < 570))] = 0      # veins: fine detail of the original white ring
scl = WHITE + (CORNER - WHITE) * sstep(r, 420, 900)[..., None] + 0.6 * det
# iris: the Ideal iris is near-black (12,15,29), a solid disc in Unreal. Dark brown instead, lighter in a ring round the pupil, with radial fibres, a dark rim, and a black pupil.
rng = np.random.default_rng(2); th = np.arctan2(yy - S / 2, xx - S / 2); nz = rng.normal(size=720); nz = np.convolve(np.r_[nz, nz[:8]], np.ones(3) / 3, 'same')[:720]
fib = nz[((th + np.pi) / (2 * np.pi) * 720).astype(int) % 720] * (0.6 + 0.4 * np.sin(r / 9.0 + 6 * nz[((th + np.pi) / (2 * np.pi) * 90).astype(int) % 90])); PUPIL = 100
BROWN = np.array([15, 27, 46.]); iris = BROWN * (1 + 0.28 * fib)[..., None] * (0.75 + 0.45 * np.exp(-((r - 150) / 45) ** 2) - 0.45 * sstep(r, 215, 285))[..., None]
iris = cv2.GaussianBlur(iris.astype(np.float32), (0, 0), 1.0) * sstep(r, PUPIL - 6, PUPIL + 10)[..., None] + np.array([6, 6, 8.]) * (1 - sstep(r, PUPIL - 6, PUPIL + 10))[..., None]
w = sstep(r, IRIS, LIMB)[..., None]; out = iris * (1 - w) + scl * w
o = sys.argv[1] if len(sys.argv) > 1 else 'l3_eyes/David_Eyes_UE.png'; cv2.imwrite(o, np.clip(out, 0, 255).astype(np.uint8)); print(o, 'sclera at r=450', out[(r > 440) & (r < 460)].mean(0).round(0))
