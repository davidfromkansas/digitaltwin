"""Sculpted locks over the hair block-out (game-style layered hair: the block-out is the opaque base cap, these are the breakup layer).
Each lock is a tapered, flattened tube that starts just under the shell surface, follows a designed flow field along the shell, and lifts at the tip.
Flow (inferred from the photos + David's note that the top is swept to his left, +x): top runs right-to-left and slightly back, the front face rises and
leans left, the sides run down and back, the crown and back run down. usage: locks.py [N=520] [seed=3] [tip_lift_mm=7] -> l5_groom/hair_locks.npz"""
import numpy as np, sys
from scipy.spatial import cKDTree
a = sys.argv; N = int(a[1]) if len(a) > 1 else 520; rng = np.random.default_rng(int(a[2]) if len(a) > 2 else 3); TIP = float(a[3]) if len(a) > 3 else 7
b = np.load('l5_groom/hair_block.npz'); S, F, T, P = b['V'], b['F'], b['T'], b['P']
fn = np.cross(S[F[:, 1]] - S[F[:, 0]], S[F[:, 2]] - S[F[:, 0]]); n = np.zeros_like(S)
for j in range(3): np.add.at(n, F[:, j], fn)
n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
def sstep(x, a_, b_): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
up, lf, bk = np.array([0, 0, 1.0]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]); topw = sstep(n[:, 2], 0.25, 0.7)[:, None]; frontw = (sstep(-n[:, 1], 0.3, 0.7) * sstep(-P[:, 1], 0.02, 0.06))[:, None]; crown = sstep(S[:, 1], 0.01, 0.07)[:, None]
flow = topw * (1 - crown) * (lf + 0.35 * bk) + frontw * (up + 0.7 * lf) + (1 - topw) * (1 - frontw) * (-up + 0.3 * bk) + crown * (0.8 * bk - up + 0.25 * lf)
flow -= n * (flow * n).sum(1, keepdims=True); flow /= np.linalg.norm(flow, axis=1, keepdims=True) + 1e-9; tree = cKDTree(S)
ar = np.linalg.norm(fn, axis=1); ti = rng.choice(len(F), N, p=ar / ar.sum()); w = rng.dirichlet([1, 1, 1], N); R0 = (S[F[ti]] * w[:, :, None]).sum(1)
K, M = 11, 14; Vs, Fs, Cs = [], [], []; ang = np.linspace(0, 2 * np.pi, M, endpoint=False)
NG = int(N * 0.16); NB = int(N * 0.6)      # first 16%: big masses (twice as wide, 1.5x as long)      # first 60%: base layer (wide, lying flat on the shell); rest: breakup layer (narrower, tips lifted, more at the front)
for li, r in enumerate(R0):
    brk = li >= NB; big = li < NG; _, i0 = tree.query(r); full = sstep(T[i0], 2, 22); L = (0.006 + 0.042 * full) * rng.uniform(0.8, 1.2); W = (0.0035 + 0.0125 * full) * rng.uniform(0.85, 1.2) * (0.7 if brk else 2.0 if big else 1.0); L *= 1.5 if big else 1.0; tip = TIP / 1000 * full * (rng.uniform(0.5, 1.5) * (1 + 1.0 * float(frontw[i0, 0])) if brk else 0.15); kick = rng.normal(0, 0.22 if brk else 0.12)
    p = r.copy(); pts, nn, tt = [], [], []
    for s in range(K):
        _, i = tree.query(p); t = flow[i] + kick * np.cross(n[i], flow[i]); t /= np.linalg.norm(t); pts.append(p.copy()); nn.append(n[i]); tt.append(t); p = p + t * L / (K - 1); p = p - n[i] * ((p - S[i]) @ n[i]) * 0.7      # step along the flow, pulled back onto the shell
    if full < 0.15: continue      # no bead-sized locks on the thin rim of the shell
    base = len(Vs) * 0 + sum(len(v) for v in Vs)
    ring = []
    for s in range(K):
        u = s / (K - 1); sd = np.cross(nn[s], tt[s]); sd /= np.linalg.norm(sd) + 1e-9; hw = W / 2 * (0.6 + 1.6 * u * (1 - u) ** 0.8) * (1 - u ** 4) ** 0.5 + 0.0002; hh = hw * (0.42 if big else 0.6); c = pts[s] + nn[s] * (-0.002 + (0.004 if brk else 0.0025) * min(u * 4, 1) + tip * u * u)
        gr = 1 + 0.16 * np.cos(ang * (5 if big else 3) + 0.6) * (np.sin(ang) > -0.2)      # grooves along the lock (strand groups), upper side only
        ring.append(c + np.outer(np.cos(ang) * gr, sd) * hw + np.outer(np.sin(ang) * gr, nn[s]) * hh)
    Vs.append(np.concatenate(ring)); lv = rng.uniform(0.75, 1.15)
    Cs.append(np.concatenate([np.full(M, lv * (0.15 + 0.85 * (s / (K - 1)) ** 0.8)) * (0.6 + 0.4 * np.cos(ang * (5 if big else 3) + 0.6)) for s in range(K)]))      # shade: dark roots, lighter tips, darker in the grooves, per-lock variation
    for s in range(K - 1):
        for m in range(M): Fs.append([base + s * M + m, base + s * M + (m + 1) % M, base + (s + 1) * M + (m + 1) % M, base + (s + 1) * M + m])
V = np.concatenate(Vs); np.savez('l5_groom/hair_locks.npz', V=V, F=np.array(Fs), C=np.clip(np.concatenate(Cs), 0, 1)); print(dict(locks=N, verts=len(V), quads=len(Fs), top_z=round(float(V[:, 2].max()), 3), x=[round(float(V[:, 0].min()), 3), round(float(V[:, 0].max()), 3)]))
