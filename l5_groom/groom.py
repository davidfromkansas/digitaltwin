"""Strand groom (master hair asset): individual hair strands rooted in the scalp skin, as in the AAA pipelines (groom first, cards derived from it).
Guides: curves traced along the flow field on the scalp, climbing from the skin to the block-out envelope (T = local hair height), as the card centre lines in cards.py.
Strands: each root joins its nearest guide (a clump); strand(u) = guide(u * len) + root offset * (1 - clump(u)) + noise, so strands gather towards the clump tip.
Length varies per strand; a small share are flyaways (no clumping, extra lift). Stubble zones (T < 5 mm) come out short automatically.
Writes l5_groom/hair_groom.npz: STR (N, KP, 3) world m, RAD (N,) root radius m, GID (N,) clump id. usage: groom.py [N=100000] [guides=3500] [seed=3] [tip_lift_mm=9]"""
import numpy as np, sys
from scipy.spatial import cKDTree
a = sys.argv; N = int(a[1]) if len(a) > 1 else 100000; NG = int(a[2]) if len(a) > 2 else 5000; rng = np.random.default_rng(int(a[3]) if len(a) > 3 else 3); TIP = float(a[4]) if len(a) > 4 else 9
import os; FUP, FBK, FHF = (float(os.environ.get(k, v)) for k, v in (('FRONT_UP', 0.65), ('FRONT_BACK', 0.35), ('FRONT_HF', 0.3))); HLN = float(os.environ.get('HAIRLINE_NOISE', 0.9))      # hairline: the thinning band varies in width every ~5 mm, so the edge is ragged like a real hairline, not one clean arc      # front lock direction (up / back share) and extra height at the front
b = np.load('l5_groom/hair_block.npz'); S, F, T, P = b['V'], b['F'], b['T'], b['P']
fn = np.cross(S[F[:, 1]] - S[F[:, 0]], S[F[:, 2]] - S[F[:, 0]]); n = np.zeros_like(S)
for j in range(3): np.add.at(n, F[:, j], fn)
n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
def sstep(x, a_, b_): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
up, lf, bk = np.array([0, 0, 1.0]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]); topw = sstep(n[:, 2], 0.25, 0.7)[:, None]; frontw = (sstep(-n[:, 1], 0.3, 0.7) * sstep(-P[:, 1], 0.02, 0.06))[:, None]; crown = sstep(S[:, 1], 0.01, 0.07)[:, None]
flow = topw * (1 - crown) * (float(os.environ.get('TOP_LF', 1.0)) * lf + 0.3 * bk) + frontw * (FUP * up + float(os.environ.get('FRONT_LF', 1.0)) * lf + FBK * bk) + (1 - topw) * (1 - frontw) * (-up + 0.3 * bk) + crown * (0.8 * bk - up + 0.25 * lf)
rs_ = (sstep(-P[:, 0], 0.01, 0.04) * np.clip((T - 2) / 16, 0, 1))[:, None] * (1 - topw) * (1 - frontw) * (1 - crown); flowB = flow.copy(); RSV = (up + 0.3 * bk) + (0.8 * up + 1.0 * bk); flow = flow + rs_ * RSV      # his right side: the longer hair above the fade is brushed up and back into the top (which sweeps to his left), so there is no parting or ridge where they meet; only the clipped stubble points down      # his right upper side: where the top (swept over to his left) meets the side (down), hair sweeps back instead of parting
Nsc = b['N'] / (np.linalg.norm(b['N'], axis=1, keepdims=True) + 1e-12); ptree = cKDTree(P)
fp = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ar = np.linalg.norm(fp, axis=1)
def roots(m): ti = rng.choice(len(F), m, p=ar / ar.sum()); w = rng.dirichlet([1, 1, 1], m); return (P[F[ti]] * w[:, :, None]).sum(1)
from collections import Counter
ec = Counter(tuple(sorted(e)) for f in F for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))); bv = np.unique([v for e, k in ec.items() if k == 1 for v in e]); btree = cKDTree(P[bv])      # edge of the hair-bearing skin: front hairline, temples, fade end
# guides, traced together
KG = 12; G0 = roots(NG); _, i0 = ptree.query(G0); full = sstep(T[i0], 2, 22); fr = frontw[i0, 0]
tm = np.maximum(topw[i0, 0], fr); L = (tm * (0.006 + 0.038 * full + 0.014 * fr * full) + (1 - tm) * np.clip(1.1 * T[i0] / 1000, 0.0018, 0.034)) * rng.uniform(0.85, 1.1, NG) * (1 - float(os.environ.get('CROWN_SHORT', 0)) * crown[i0, 0] * tm);      # CROWN_SHORT: top hair is cut shorter toward the crown (profile photos), so no long locks stick out behind the head; sides and back are clipper-graded: length follows the local hair depth, so nothing hangs over the fade
hf = rng.uniform(0.62, 1.08, NG) * (1 + FHF * fr) * (1 + (float(os.environ.get('TOP_H', 1)) - 1) * np.maximum(topw[i0, 0], fr)) * (0.82 + 0.18 * sstep(np.abs(G0[:, 0]), 0.012, 0.055)); lift = rng.random(NG) < 0.15; tip = TIP / 1000 * full * rng.uniform(0.2, 1.0, NG) * (0.3 + 0.7 * topw[i0, 0]) * (1 - 0.8 * fr) * lift; kick = rng.normal(0, 0.16, NG) * (1 + 1.0 * full) * (1 - 0.65 * fr)
OVH = rng.uniform(0.15, 0.85, NG)      # how far each lock may hang down over shorter hair: varied per lock, so the long hair ends at staggered heights, not along one line
OUTW = (np.sign(G0[:, 0]) * float(os.environ.get('OUT_W', 0.012)) * sstep(T[i0], 10, 22) * sstep(np.abs(G0[:, 0]), 0.035, 0.065) * (1 - 0.5 * fr))[:, None] * lf      # upper sides: the longer hair stands out sideways, so from the front the hair is wider than the forehead (front photo)
p = G0.copy(); GC = np.zeros((NG, KG, 3)); alive = np.ones(NG, bool); tp_ = None
for s in range(KG):
    u = s / (KG - 1); d_, i = ptree.query(p); nn_ = Nsc[i]; fl_ = flowB[i] + rs_[i0] * RSV; t = fl_ - nn_ * (fl_ * nn_).sum(1, keepdims=True); t = t + kick [:, None] * np.cross(nn_, t); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9      # the brush-up amount is fixed by the guide's root, so a guide never reverses along its length (reversing guides died and left a bare strip)
    if tp_ is not None: alive &= (t * tp_).sum(1) > 0.5      # a guide that turns sharply (edge of the scalp patch, ear cut-out) stops there
    tp_ = t
    GC[:, s] = p + nn_ * (-0.0008 * (1 - u) + 0.0004 * u + np.maximum(hf * T[i] / 1000, 0.0018) * (1 - (1 - u) ** 1.6) + tip * u * u)[:, None] + OUTW * u ** 1.3
    alive &= d_ < 0.004; alive &= T[i] > OVH * T[i0]      # top hair does not hang down over the shorter clipper-graded sides (no overhang line above the fade)
    q = p + t * (L / (KG - 1))[:, None] * alive[:, None]; _, i2 = ptree.query(q); p = q - Nsc[i2] * ((q - P[i2]) * Nsc[i2]).sum(1, keepdims=True) * 0.7
for _ in range(3): GC[:, 1:-1] = 0.5 * GC[:, 1:-1] + 0.25 * (GC[:, :-2] + GC[:, 2:])      # smooth the guides
# strands
BAND = 0.3      # the 4-15 mm hair just above the stubble is thinned, so it grades into the stubble instead of sitting above it as a solid dark band
def tmpl(X): az_ = np.abs(np.degrees(np.arctan2(X[:, 0], -(X[:, 1] + 0.02)))); return sstep(az_, 52, 62) * (1 - sstep(az_, 80, 88)) * sstep(X[:, 2], 1.625, 1.65)      # temple: forehead corner down to the sideburn, where hair thins in over a wide band
KP = 10; R0 = roots(int(N * 1.12)); _, ir0 = ptree.query(R0); NS = int(N * 0.8); Rs = roots(NS * 6); _, is_ = ptree.query(Rs); Rs = Rs[rng.random(len(Rs)) < (1 - sstep(T[is_], 5, 13)) * sstep(T[is_], 0.3, 1.5)][:NS]      # extra stubble roots in the fade
R0 = np.concatenate([R0, Rs]); _, ir0 = ptree.query(R0); dB = btree.query(R0)[0]; R0 = R0[rng.random(len(R0)) < (0.55 + 0.45 * sstep(T[ir0], 0.4, 9) * (1 - BAND * sstep(np.abs(np.degrees(np.arctan2(R0[:, 0], -(R0[:, 1] + 0.02)))), 95, 125) * sstep(T[ir0], 3, 7) * (1 - sstep(T[ir0], 9, 19)))) * (0.08 + 0.92 * sstep(dB, 0.0, 0.013 * (0.55 + HLN * (0.5 + 0.5 * np.sin(R0[:, 0] * 900 + 1.3) * np.sin(R0[:, 2] * 700 + R0[:, 1] * 500))))) * sstep(T[ir0], 0.3, 1.1) * (1 - 0.3 * tmpl(R0) * (1 - sstep(dB, 0.001, 0.016)))]; N = len(R0)      # density thins out towards the hairline
gtree = cKDTree(G0); _, g = gtree.query(R0); _, ir = ptree.query(R0); off = R0 - G0[g]; nr = Nsc[ir]; off -= nr * (off * nr).sum(1, keepdims=True)
fly = rng.random(N) < 0.006; dB = btree.query(R0)[0]; dB = dB * (1 - 0.2 * tmpl(R0)); ls = np.clip(rng.normal(0.9, 0.12, N), 0.45, 1.0) * (0.12 + 0.88 * sstep(dB, 0.0005, 0.012) ** 1.5) * (0.8 + 0.2 * sstep(T[ir], 1, 10)); ls = ls * (1 - sstep(T[ir], 3, 8) * (1 - sstep(T[ir], 20, 30)) * rng.uniform(0, 0.72, N)); ls = ls * np.where((T[ir] < 25) & (tm[g] < 0.3), np.clip(T[ir] / 1000 / np.maximum(L[g], 1e-4), 0.4, 1.3), 1); uu = np.linspace(0, 1, KP)[None] * ls[:, None]      # strand ends at ls of its guide; in the fade each strand takes the length at its own root, not its guide's, so the grade has no guide-sized patches
x = uu * (KG - 1); x0 = np.clip(np.floor(x).astype(int), 0, KG - 2); fx = (x - x0)[..., None]; base = GC[g[:, None], x0] * (1 - fx) + GC[g[:, None], x0 + 1] * fx
cl = np.where(fly[:, None], 0.0, float(os.environ.get('CLUMP', 0.42)) * uu ** 0.6 * (1 - float(os.environ.get('TIP_OPEN', 0)) * uu ** 3))[..., None]; jit = rng.normal(0, 1, (N, 3)); jit -= nr * (jit * nr).sum(1, keepdims=True); wob = rng.normal(0, 1, (N, 3))      # TIP_OPEN: locks spread again toward the tip, so tufts end soft and not in a point
sh = (1 - sstep(L[g] * ls, 0.004, 0.028))[:, None, None]      # short clipper-cut hair bristles: it stands off the skin in slightly different directions instead of lying combed (no flat sheen band)
STR = base + off[:, None] * (1 - cl * (1 - sh)) + jit[:, None] * (0.0006 * uu[..., None] ** 1.5 + np.minimum(0.006, 0.3 * L[g][:, None, None]) * sh * uu[..., None]) + nr[:, None] * np.minimum(0.004, 0.3 * L[g][:, None, None]) * sh * uu[..., None] + (wob[:, None] * 0.002 + nr[:, None] * 0.003) * (uu[..., None] ** 2) * fly[:, None, None]
ws_ = sstep(sh, 0.2, 0.6); STR = STR * (1 - ws_) + (STR[:, :1] + (STR[:, -1:] - STR[:, :1]) * np.linspace(0, 1, KP)[None, :, None]) * ws_      # clipped stubble is straight bristle, not a curved lock
ln_ = np.linalg.norm(np.diff(STR, axis=1), axis=2).sum(1); k_ = np.minimum(1, 0.072 / ln_)[:, None, None]; STR = STR[:, :1] + (STR - STR[:, :1]) * k_      # no lone spikes longer than the cut
STR[:, 0] = R0 - nr * 0.0008      # root exactly in the skin
RAD = rng.uniform(0.000035, 0.00005, N) * (1 + 0.3 * sh[:, 0, 0])      # clipped hair shows its full shaft width
# baby hairs: fine, short, sparse hairs right at the forehead hairline and temple corners, so the edge thins out instead of ending in a line
Rb = roots(400000); azb = np.abs(np.degrees(np.arctan2(Rb[:, 0], -(Rb[:, 1] + 0.02)))); Rb = Rb[(btree.query(Rb)[0] < 0.0035) & (azb < 74) & (Rb[:, 2] > 1.60) & ~((azb > 62) & (Rb[:, 2] < 1.67))]; Rb = Rb[rng.random(len(Rb)) < 0.5][:3500]; NB = len(Rb)
_, ib = ptree.query(Rb); nb_ = Nsc[ib]; tb = flow[ib] - nb_ * (flow[ib] * nb_).sum(1, keepdims=True); tb /= np.linalg.norm(tb, axis=1, keepdims=True) + 1e-9; jb = rng.normal(0, 0.55, (NB, 3)); jb -= nb_ * (jb * nb_).sum(1, keepdims=True); tb = tb + jb; tb /= np.linalg.norm(tb, axis=1, keepdims=True)
ub = np.linspace(0, 1, KP)[None, :, None]; lb = rng.uniform(0.003, 0.011, NB)[:, None, None]; SB = (Rb - nb_ * 0.0008)[:, None] + (tb[:, None] * ub + nb_[:, None] * (0.45 * ub - 0.25 * ub * ub)) * lb
STR = np.concatenate([STR, SB]); RAD = np.concatenate([RAD, rng.uniform(0.000016, 0.000026, NB)]); g = np.concatenate([g, np.zeros(NB, g.dtype)]); sh = np.concatenate([sh, np.full((NB, 1, 1), 0.6)]); fly = np.concatenate([fly, np.zeros(NB, bool)]); N = len(STR); print('baby hairs', NB)
np.savez('l5_groom/hair_groom.npz', STR=STR.astype(np.float32), RAD=RAD.astype(np.float32), GID=g.astype(np.int32), SHORT=sh[:, 0, 0].astype(np.float32))
ln = np.linalg.norm(np.diff(STR, axis=1), axis=2).sum(1); print(dict(strands=N, stubble_lt6mm=int((ln < 0.006).sum()), guides=NG, points=KP, length_mm_p5_p50_p95=[round(float(v) * 1000, 1) for v in np.percentile(ln, [5, 50, 95])], flyaways=int(fly.sum()), strands_per_cm2=round(N / (ar.sum() / 2 * 1e4), 0), top_z=round(float(STR[..., 2].max()), 3), x=[round(float(STR[..., 0].min()), 3), round(float(STR[..., 0].max()), 3)]))
