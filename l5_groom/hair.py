"""David's hair as strand ribbons on the fit54 head, plus the scalp darkening under it.
Sources: front hairline height from the capture (l5_groom/_scalp.jpg: capture luminance on the scalp, hairline about z = 1.697 m at the centre, falling to 1.665 at 60 deg);
sides, back, lengths and flow from the four photos (refs/photos), read by eye, not measured: skin fade at the sides and nape growing to about 16 mm at the parietal ridge,
20-48 mm on top, longest at the front where it stands up, clumped into spikes; the back lies down.
Head frame: x = his left, -y = front, z = up, metres. az = angle round the vertical axis through (0, -0.02), 0 = front, 180 = back.
 hairline z_h(|az|) = HL table below; h = height above it. Ears are cut out (|x| > 85 mm below z = 1.64).
 length: sides/back L_side = FADE table of height relative to the FULL line, faded to 0 over the 8 mm above the hairline; top L_top = 26 + 12 * frontness (mm); blended by how much the scalp faces up; the front (|az| < 45) has no fade.
 flow: sides lie down along the scalp; top stands up, leaning forward at the front and back/down behind the crown; strands in a clump (cell about CL mm) converge on a shared tip.
Writes l5_groom/hair.npz (V world m, F), l5_groom/hair_ref.json, <skin_out.png> (skin * (1 - DARK * coverage)).
usage: hair.py <skin_in.png> <skin_out.png> [N=60000] [width_mm=0.12] [DARK=0.8] [CL=13]"""
import numpy as np, cv2, json, sys
sys.path.insert(0, 'l4_skin'); import common as cm
a = sys.argv; N, WID, DARK, CL = [float(a[i]) if len(a) > i else d for i, d in ((3, 60000), (4, 0.12), (5, 0.8), (6, 13))]
HL = ([0, 30, 50, 62, 68, 73, 84, 90, 108, 118, 140, 180], [1.697, 1.695, 1.675, 1.640, 1.615, 1.606, 1.600, 1.604, 1.628, 1.575, 1.548, 1.538])
FULL = ([0, 45, 70, 90, 110, 140, 180], [1.700, 1.685, 1.632, 1.630, 1.627, 1.608, 1.591])      # height where the sides reach full dark hair (photos, by eye)
FADE = ([-.045, -.028, -.012, .004, .020, .036, .052], [0.2, 0.5, 1.0, 1.9, 3.8, 8.5, 17.0])      # length mm vs height relative to FULL
def sstep(x, a_, b_): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
def fields(X, Nn):
    """-> length mm (0 = no hair), frontness, top weight, |az|"""
    az = np.abs(np.degrees(np.arctan2(X[:, 0], -(X[:, 1] + 0.02)))); wob = 0.0012 * np.sin(X[:, 0] * 260) * np.cos(X[:, 1] * 190); h = X[:, 2] - np.interp(az, *HL) + wob
    top = sstep(Nn[:, 2], 0.35, 0.7); fr = np.clip((-X[:, 1] - 0.02) / 0.08, 0, 1); f = 1 - sstep(az, 25, 45); rel = X[:, 2] - np.interp(az, *FULL); rel = np.where(rel > 0, rel * (1 - 0.3 * sstep(az, 50, 72) - 0.1 * sstep(az, 105, 145)), rel); L = np.interp(rel, *FADE) * sstep(h, 0, 0.018 + 0.006 * sstep(az, 45, 60) * (1 - sstep(az, 84, 95))) * (1 - top) + (26 + 12 * fr) * top; L = np.maximum(L, f * sstep(h, 0, 0.004) * (38 + 10 * fr))
    L = L * (1 - (1 - (0.1 + 0.9 * sstep(az - np.interp(X[:, 2], [1.606, 1.615, 1.640, 1.675, 1.690], [73, 68, 62, 50, 45]), 0, 24))) * (1 - top) * (az < 95) * (X[:, 2] < 1.69))      # temple: from the front edge the hair starts as stubble and lengthens backwards over about 16 degrees (no hard vertical edge beside the forehead)
    L = np.maximum(L, (1.0 + 1.6 * sstep(X[:, 2], 1.612, 1.65)) * sstep(az, 50, 70) * (1 - sstep(az, 84, 92)) * sstep(h, 0.0, 0.010) * sstep(az - np.interp(X[:, 2], [1.606, 1.615, 1.640, 1.675], [73, 68, 62, 50]), 0, 16) * (1 - top) * (X[:, 2] < 1.67))      # side-front, below the hair and in front of the ear: clipper stubble (1 to 2.6 mm), not bare skin
    L = np.where((h > 0.002) & ~((np.abs(X[:, 0]) > 0.085) & (X[:, 2] < 1.64) & (az > 86)) & (X[:, 2] > 1.53), L, 0); return L, fr, top, az
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'].astype(float), g['T'], g['M']; Ts = T[M == 0]; fn = np.cross(V[Ts[:, 1]] - V[Ts[:, 0]], V[Ts[:, 2]] - V[Ts[:, 0]]); vn = np.zeros_like(V)
for j in range(3): np.add.at(vn, Ts[:, j], fn)
vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12; rng = np.random.default_rng(11)
# roots: area-weighted on scalp triangles, thinned where the hair is stubble
c = V[Ts].mean(1); Lc, _, _, _ = fields(c, vn[Ts].mean(1)); wt = np.linalg.norm(fn, axis=1) * np.where(Lc > 0, np.clip(Lc / 4, 0.25, 1), 0); ti = rng.choice(len(Ts), int(N), p=wt / wt.sum()); b = rng.dirichlet([1, 1, 1], int(N))
P = (V[Ts[ti]] * b[:, :, None]).sum(1); Nr = (vn[Ts[ti]] * b[:, :, None]).sum(1); Nr /= np.linalg.norm(Nr, axis=1, keepdims=True); L, fr, top, az = fields(P, Nr); k = L > 0; P, Nr, L, fr, top, az = P[k], Nr[k], L[k], fr[k], top[k], az[k]; n = len(P)
def tang(d): t = d - Nr * (Nr @ d)[:, None]; return t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-9)
up = np.array([0, 0, 1.0]); dn, fw, bk = tang(-up), tang(np.array([0, -1.0, 0])), tang(np.array([0, 1.0, 0])); crown = sstep(P[:, 1], 0.0, 0.05)[:, None]; frc = fr[:, None]; tp = top[:, None]; f = (1 - sstep(az, 25, 45))[:, None]
SW = np.array([1.0, 0, 0])      # sweep: the whole top leans to his left (+x is his left in this frame, checked against the brows), strongest at the front (front photo)
d_side = (0.22 + 0.45 * sstep(L, 6, 16))[:, None] * Nr + dn + 0.25 * bk      # the longer hair at the top of the sides stands off the head (hair wider than the forehead from the front)
out = np.c_[np.clip(P[:, 0] / 0.06, -1, 1), np.zeros(n), np.zeros(n)]
d_top = (1 - crown) * (0.5 * Nr + 0.55 * up + 0.2 * frc * fw + 0.15 * out + SW * (0.6 + 0.3 * frc)) + crown * (0.3 * Nr + bk + 0.6 * dn)     # top leans out to the sides (low wide dome), crown and back lie down
d_front = 1.1 * up + 0.3 * Nr + 0.15 * fw + 0.1 * out + SW * 0.8
w_long = np.maximum(tp, sstep(L, 14, 28)[:, None]); d0 = (1 - w_long) * d_side + w_long * ((1 - f * (1 - crown)) * d_top + f * (1 - crown) * d_front); d0 /= np.linalg.norm(d0, axis=1, keepdims=True)
# clumps: cell id from a jittered CL-mm grid on (x, y, z); every strand in a cell shares a direction kick and a tip point
cid = np.floor((P + rng.normal(0, 0.0008, P.shape)) / (CL / 1000)).astype(np.int64); key = cid[:, 0] * 73856093 ^ cid[:, 1] * 19349663 ^ cid[:, 2] * 83492791; _, inv = np.unique(key, return_inverse=True); nc = inv.max() + 1
kick = rng.normal(0, 0.28, (nc, 3))[inv]; cLf = rng.uniform(0.85, 1.12, nc)[inv]; cP = np.zeros((nc, 3)); np.add.at(cP, inv, P); cnt = np.bincount(inv, minlength=nc)[:, None]; cP = (cP / cnt)[inv]; cD = np.zeros((nc, 3)); np.add.at(cD, inv, d0); cD = (cD / cnt)[inv] + kick; cD /= np.linalg.norm(cD, axis=1, keepdims=True)      # each lock has its own lean and length (ragged outline)
lng = sstep(L, 6, 20)[:, None]; d0 = d0 * (1 - 0.75 * lng) + cD * 0.75 * lng + rng.normal(0, 0.05, (n, 3)) * lng; fly = (rng.random(n) < 0.004)[:, None] * lng; d0 = d0 + fly * rng.normal(0, 0.5, (n, 3)); d0 /= np.linalg.norm(d0, axis=1, keepdims=True)
Lm = L / 1000 * (1 + 0.35 * (w_long * (1 - crown))[:, 0]) * rng.uniform(0.75, 1.1, n) * (1 - lng[:, 0] * (1 - cLf)) * (1 + 0.25 * fly[:, 0]); CV = 0.5 * (1 - fly); cL = np.zeros(nc); np.maximum.at(cL, inv, Lm); tip = cP + cD * cL[inv][:, None]       # locks: strands follow their clump's direction nearly parallel and converge only by CV at the tip; lengths feathered; 1.2% flyaways leave the lock
SEG = 6; Vs = np.zeros((n, SEG + 1, 2, 3)); side = np.cross(d0, rng.normal(0, 1, (n, 3))); side /= np.linalg.norm(side, axis=1, keepdims=True); grav = np.array([0, 0, -1.0]); bend = grav * 0.3 + SW * 0.8 * (w_long * (1 - crown))      # locks rise from the root, then tip over to his left
for s in range(SEG + 1):
    t = s / SEG; free = P + d0 * (Lm * t)[:, None] + bend * (Lm * t * t)[:, None] * lng; p = free * (1 - CV * lng * t * t) + (tip + grav * 0.3 * cL[inv][:, None]) * (CV * lng * t * t) + rng.normal(0, 0.0003, (n, 3)) * lng * t
    hw = WID / 2000 * (1 - 0.8 * t ** 2); Vs[:, s, 0] = p - side * hw; Vs[:, s, 1] = p + side * hw
idx = np.arange(n * (SEG + 1) * 2).reshape(n, SEG + 1, 2); F = np.concatenate([np.stack([idx[:, s, 0], idx[:, s, 1], idx[:, s + 1, 1], idx[:, s + 1, 0]], 1) for s in range(SEG)])
np.savez('l5_groom/hair.npz', V=Vs.reshape(-1, 3), F=F)
# scalp darkening
G = cm.geo(2048); X, Nt = G['X'].astype(float), G['N'].astype(float); sk = M[G['ti']] == 0; Lt, _, _, _ = fields(X, Nt); cov = np.where(sk, np.clip(Lt / 3, 0, 1) ** 0.6, 0); im = cv2.imread(a[1]).astype(np.float32); S = im.shape[0]; Fm = np.zeros((S, S), np.float32); Fm[G['ys'], G['xs']] = cov; Mk = np.zeros((S, S), np.float32); Mk[G['ys'], G['xs']] = 1; Fm = cv2.GaussianBlur(Fm, (0, 0), 2.5) / np.maximum(cv2.GaussianBlur(Mk, (0, 0), 2.5), 1e-3)      # blur inside the UV islands only (else a pale line at the seam)
cv2.imwrite(a[2], np.clip(im * (1 - DARK * Fm[..., None]), 0, 255).astype(np.uint8))
rep = dict(strands=int(n), quads=int(len(F)), clumps=int(nc), length_mm_p5_p50_p95=[round(float(v), 1) for v in np.percentile(L, [5, 50, 95])], top_z_m=round(float(Vs[..., 2].max()), 3), scalp_top_z_m=round(float(V[np.unique(Ts)][:, 2].max()), 3), x_range_m=[round(float(Vs[..., 0].min()), 3), round(float(Vs[..., 0].max()), 3)], y_range_m=[round(float(Vs[..., 1].min()), 3), round(float(Vs[..., 1].max()), 3)])
json.dump(rep, open('l5_groom/hair_ref.json', 'w'), indent=1); print(rep)
