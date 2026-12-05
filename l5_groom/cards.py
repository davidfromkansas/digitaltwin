"""Hair cards over the hair cap (game hair-card setup David asked for): textured planes following the flow field on the block-out shell.
Layers: base (dense clump tiles, lying on the cap), breakup (medium tiles, tips lifted, rolled), transition (stubble tile along the thin rim = hairline / fade), flyaways (wisp tile).
Each card: KR rows x 3 columns of vertices (arched across) = (KR-1)*4 triangles. Two UV sets: UV0 = tile in l5_groom/card_atlas.png (shells overlap, 8 tiles),
UV1 = one unique cell per card in a square grid, for the per-card occlusion map (l5_groom/card_ao.png, written here).
Occlusion is computed, not ray-baked: for every card texel, the amount of other hair lying further out from the scalp within 9 mm, mapped to 0.25..1; roots are darker.
Normals are bent towards the cap normal (0.65) so the cards shade as one volume. Flow as in locks.py (top swept to his left, +x).
Writes l5_groom/hair_cards.npz (V, F quads, UV0, UV1, N, TEX) and l5_groom/hair_cap.npz (cap shrunk 2.5 mm). usage: cards.py [tris=50000] [seed=3] [tip_lift_mm=9]"""
import numpy as np, sys, cv2, os
from scipy.spatial import cKDTree
a = sys.argv; NTRI = int(a[1]) if len(a) > 1 else 50000; rng = np.random.default_rng(int(a[2]) if len(a) > 2 else 3); TIP = float(a[3]) if len(a) > 3 else 9
b = np.load('l5_groom/hair_block.npz'); S, F, T, P = b['V'], b['F'], b['T'], b['P']
fn = np.cross(S[F[:, 1]] - S[F[:, 0]], S[F[:, 2]] - S[F[:, 0]]); n = np.zeros_like(S)
for j in range(3): np.add.at(n, F[:, j], fn)
n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
def sstep(x, a_, b_): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
up, lf, bk = np.array([0, 0, 1.0]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]); topw = sstep(n[:, 2], 0.25, 0.7)[:, None]; frontw = (sstep(-n[:, 1], 0.3, 0.7) * sstep(-P[:, 1], 0.02, 0.06))[:, None]; crown = sstep(S[:, 1], 0.01, 0.07)[:, None]
flow = topw * (1 - crown) * (lf + 0.35 * bk) + frontw * (up + 0.7 * lf) + (1 - topw) * (1 - frontw) * (-up + 0.3 * bk) + crown * (0.8 * bk - up + 0.25 * lf)
flow -= n * (flow * n).sum(1, keepdims=True); flow /= np.linalg.norm(flow, axis=1, keepdims=True) + 1e-9; tree = cKDTree(S)
KR = 7; NC = NTRI // ((KR - 1) * 4); ar = np.linalg.norm(fn, axis=1); tf = T[F].mean(1); fullf = sstep(tf, 2, 22)
LAY = [('base', 0.50, ar * (0.25 + fullf)), ('break', 0.26, ar * fullf ** 1.5), ('hairline', 0.10, ar * (tf > 0.3) * (tf < 9) * (0.2 + frontw[F, 0].mean(1))), ('trans', 0.10, ar * (tf > 0.3) * (tf < 6) * (1 - frontw[F, 0].mean(1))), ('fly', 0.04, ar * fullf ** 2)]
Nsc = b['N'] / (np.linalg.norm(b['N'], axis=1, keepdims=True) + 1e-12); ptree = cKDTree(P)      # scalp skin: the cards are rooted here and climb to the block-out envelope (T = its local height)
Vs, Ns, U0, lay_id = [], [], [], []
for li, (nm, frac, pw) in enumerate(LAY):
    N = int(round(NC * frac)); ti = rng.choice(len(F), N, p=pw / pw.sum()); w = rng.dirichlet([1, 1, 1], N); R0 = (P[F[ti]] * w[:, :, None]).sum(1)
    for r in R0:
        _, i0 = ptree.query(r); full = sstep(T[i0], 2, 22); fr = float(frontw[i0, 0])
        if nm == 'base': L = (0.010 + 0.036 * full) * rng.uniform(0.85, 1.2); W = (0.008 + 0.014 * full) * rng.uniform(0.85, 1.2); hf = rng.uniform(0.45, 0.95); tip = 0.0; kick = rng.normal(0, 0.10); roll = rng.normal(0, 0.15); tile = rng.integers(0, 4)
        elif nm == 'break': L = (0.014 + 0.038 * full) * rng.uniform(0.8, 1.25); W = (0.006 + 0.012 * full) * rng.uniform(0.8, 1.2); hf = rng.uniform(0.9, 1.1); tip = TIP / 1000 * full * rng.uniform(0.2, 1.0) * (1 + 1.0 * fr); kick = rng.normal(0, 0.22); roll = rng.normal(0, 0.45); tile = rng.integers(4, 6) if rng.random() < 0.6 else rng.integers(0, 4)
        elif nm == 'hairline': L = rng.uniform(0.014, 0.030); W = rng.uniform(0.007, 0.012); hf = rng.uniform(0.6, 1.0); tip = TIP / 1000 * fr * rng.uniform(0, 0.6); kick = rng.normal(0, 0.2); roll = rng.normal(0, 0.3); tile = rng.integers(4, 7)
        elif nm == 'trans': L = rng.uniform(0.008, 0.015); W = rng.uniform(0.009, 0.014); hf = 0.7; tip = 0.0; kick = rng.normal(0, 0.15); roll = rng.normal(0, 0.08); tile = 7
        else: L = (0.02 + 0.035 * full) * rng.uniform(0.8, 1.3); W = 0.012; hf = 1.1; tip = TIP / 1000 * rng.uniform(1.0, 2.0); kick = rng.normal(0, 0.4); roll = rng.normal(0, 0.8); tile = 6
        p = r.copy(); rows, rn = [], []
        for s in range(KR):
            u = s / (KR - 1); d_, i = ptree.query(p); nn_ = Nsc[i]; t = flow[i] - nn_ * (flow[i] @ nn_); t = t + kick * np.cross(nn_, t); t /= np.linalg.norm(t) + 1e-9; sd = np.cross(nn_, t); sd /= np.linalg.norm(sd) + 1e-9
            sd2 = np.cos(roll) * sd + np.sin(roll) * nn_; nc_ = np.cross(t, sd2); hgt_ = -0.0008 + hf * T[i] / 1000 * (1 - (1 - u) ** 1.6) + tip * u * u + (0.0012 if nm == 'trans' else 0.0) * min(u * 4, 1); c = p + nn_ * hgt_; hw = W / 2 * (0.75 + 0.25 * min(u * 3, 1))
            rows.append(np.stack([c - sd2 * hw, c + nc_ * W * 0.10, c + sd2 * hw])); rn.append(np.tile(0.65 * nn_ + 0.35 * nc_, (3, 1)))
            if d_ < 0.004: p = p + t * L / (KR - 1); _, i2 = ptree.query(p); p = p - Nsc[i2] * ((p - P[i2]) @ Nsc[i2]) * 0.7      # walk along the flow on the scalp; stop at the edge of the haired area
        Vs.append(np.concatenate(rows)); Ns.append(np.concatenate(rn)); lay_id.append(li)
        fl = rng.random() < 0.5; uu = np.array([0.03, 0.5, 0.97]); uu = 1 - uu if fl else uu
        U0.append(np.stack([np.tile((tile + uu) / 8, KR), np.repeat(np.linspace(0.005, 0.995, KR), 3)], 1))
n_c = len(Vs); V = np.concatenate(Vs); Nv = np.concatenate(Ns); Nv /= np.linalg.norm(Nv, axis=1, keepdims=True); UV0 = np.concatenate(U0)
q = np.array([[r_ * 3 + c_, (r_ + 1) * 3 + c_, (r_ + 1) * 3 + c_ + 1, r_ * 3 + c_ + 1] for r_ in range(KR - 1) for c_ in range(2)]); Fq = (q[None] + (np.arange(n_c) * KR * 3)[:, None, None]).reshape(-1, 4)
# UV1: unique cell per card
g = int(np.ceil(np.sqrt(n_c))); cell = 2048 // g; cu, cv_ = np.arange(n_c) % g, np.arange(n_c) // g; pad = 2.5 / 2048
lu = np.tile(np.array([0.0, 0.5, 1.0]), KR); lv = np.repeat(np.linspace(0, 1, KR), 3); cs = cell / 2048
UV1 = np.stack([(cu[:, None] * cs + pad + lu[None] * (cs - 2 * pad)).ravel(), (cv_[:, None] * cs + pad + lv[None] * (cs - 2 * pad)).ravel()], 1)
# occlusion per vertex: other hair further out from the scalp within 9 mm, plus the root-to-tip term; rasterised into each card's UV1 cell
card_of = np.repeat(np.arange(n_c), KR * 3); _, iv = ptree.query(V); hgt = ((V - P[iv]) * Nsc[iv]).sum(1); kt = cKDTree(V); nb = kt.query_ball_point(V, 0.009); occ = np.zeros(len(V))
for k, l_ in enumerate(nb):
    l_ = np.asarray(l_); o = l_[card_of[l_] != card_of[k]]; occ[k] = np.clip((hgt[o] - hgt[k] - 0.0005) / 0.004, 0, 1).sum()
ao = (0.25 + 0.75 * np.exp(-occ / np.percentile(occ, 85))) * (0.55 + 0.45 * np.minimum(lv[None].repeat(n_c, 0).ravel() * 2.5, 1))
img = np.zeros((2048, 2048), np.float32)
for k in range(n_c):
    blk = cv2.resize(ao[k * KR * 3:(k + 1) * KR * 3].reshape(KR, 3).astype(np.float32), (cell, cell), interpolation=cv2.INTER_LINEAR); y0 = 2048 - (cv_[k] + 1) * cell; img[y0:y0 + cell, cu[k] * cell:(cu[k] + 1) * cell] = blk[::-1]
cv2.imwrite('l5_groom/card_ao.png', np.clip(img * 255, 0, 255).astype(np.uint8))
R = os.path.abspath('l5_groom').replace(chr(92), '/')
np.savez('l5_groom/hair_cards.npz', V=V, F=Fq, UV0=UV0, UV1=UV1, N=Nv, TEX=np.array([R + '/card_atlas.png', R + '/card_ao.png']), LAYER=np.repeat(lay_id, KR * 3))
print(dict(cards=n_c, per_layer={LAY[i][0]: int((np.array(lay_id) == i).sum()) for i in range(len(LAY))}, tris=int(len(Fq) * 2), verts=len(V), uv1_cell_px=cell, ao_p5_p50_p95=[round(float(v), 2) for v in np.percentile(ao, [5, 50, 95])], top_z=round(float(V[:, 2].max()), 3), x=[round(float(V[:, 0].min()), 3), round(float(V[:, 0].max()), 3)]))
