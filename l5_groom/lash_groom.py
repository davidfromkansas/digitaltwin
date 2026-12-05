"""Eyelashes as real hair strands (same render path as the head hair and brows), replacing the alpha-card lashes, whose painted strands cross each other and read as inked strokes up close.
Foundation: the head's own lash cards (material 6 of l4_skin/head_uv.npz) give where the lid margin is and which way lashes leave it. Each card -> NU (upper lid) or NL (lower lid) strands rooted
along the card's root edge (the vertices nearest the eyeball centre), leaving along the card's first third and then running straight: David's lashes are short and straight, pointing forward and
slightly down, not long and curled like the cards. Lengths: KU / KL of the card length, x 0.7-1.0 per strand. Lower lashes are few and short (his are almost invisible).
Writes l5_groom/lash_groom.npz (STR m, RAD m). usage: lash_groom.py [NU=3] [NL=1] [KU=0.55] [KL=0.3] [radius_um=32] [droop_deg=8]"""
import numpy as np, sys, collections
a = [float(x) for x in sys.argv[1:]]; NU, NL, KU, KL, RU, DR = (a + [3, 1, 0.55, 0.3, 32, 8][len(a):]); rng = np.random.default_rng(11)
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'].astype(float), g['T'], g['M']; F = np.where(M == 6)[0]; par = {}
import os
if os.environ.get('LASH_NEUTRAL'):      # lid reshaped in the DNA (l3_eyes/eye_corners.py): carry the lash cards along with it (DNA cm, y up, z forward -> here m, z up, -y forward)
    c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; N0 = np.load('l3_eyes/dna_fit54t_neutral.npz'); N1 = np.load(os.environ['LASH_NEUTRAL'])      # cards, lid and globes all straight from the DNA, so the roots sit on this lid exactly (head_uv.npz's cards are from an older fit, up to 2 mm off)
    Lv = c_(N1['P_eyelashes_lod0_mesh'].astype(float)); Ev = [c_(N0[f'P_eye{s_}_lod0_mesh'].astype(float)) for s_ in ('Left', 'Right')]; Lf = N0['F_eyelashes_lod0_mesh']
    V = np.vstack([Lv] + Ev); o1 = len(Lv); o2 = o1 + len(Ev[0]); EF = [N0[f'F_eye{s_}_lod0_mesh'] for s_ in ('Left', 'Right')]
    T = np.vstack([Lf, EF[0] + o1, EF[1] + o2]); M = np.r_[np.full(len(Lf), 6), np.full(len(EF[0]), 3), np.full(len(EF[1]), 4)]; F = np.where(M == 6)[0]
def f(x):
    while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in T[F]:
    for b in t[1:]: par[f(int(b))] = f(int(t[0]))
cards = collections.defaultdict(list)
for v in par: cards[f(v)].append(v)
out = []; n = collections.Counter(); u6 = np.linspace(0, 1, 6)[:, None]
for vs in cards.values():
    P = V[np.array(vs)]; E = V[np.unique(T[M == (3 if P[:, 0].mean() > 0 else 4)])].mean(0); d = np.linalg.norm(P - E, axis=1); t = (d - d.min()) / max(np.ptp(d), 1e-9)
    if len(P) < 4 or (t < .25).sum() < 2 or (t > .75).sum() < 1: continue
    up = P[:, 2].mean() > E[2]; sx = 0.; R0 = P[t < .25]; c0 = R0.mean(0); c1 = P[(t >= .25) & (t < .6)].mean(0) if ((t >= .25) & (t < .6)).any() else P[t > .75].mean(0); tip = P[t > .75].mean(0)
    ax = np.linalg.svd(R0 - c0)[2][0]; hw = np.abs((R0 - c0) @ ax).max(); dr = c1 - c0; dr /= np.linalg.norm(dr); L = np.linalg.norm(tip - c0) * (KU if up else KL)
    if up:      # upper lashes leave the lid forwards (-y), DR degrees below horizontal, keeping 60 % of the card's sideways fan; following the card's own direction made them hang down across the iris
        sx = np.clip(abs(c0[0] - E[0]) / .013, 0, 1)      # 0 at mid-lid, 1 at either corner (lid is ~26 mm wide): lashes shorten and fan less toward the corners, where long ones tangled over the eye white
        dr = np.array([.3 * (1 - sx) * dr[0] + float(os.environ.get("LASH_OUT", 0)) * (1 - .85 * sx) * np.sign(E[0]), -1.0, -np.tan(np.radians(DR * (1 - float(os.environ.get('LASH_ENDUP', .5)) * sx)))]); dr /= np.linalg.norm(dr); L = min(L, .004) * (1 - .8 * min(sx / float(os.environ.get('LASH_END', .78)) * .78, 1) ** float(os.environ.get('LASH_TAPER', 1.5)))      # toward the corners the lid margin drops away, so lashes angled down there hung over the eye white: tilt them up instead
    k = int(NU if up else NL); k = (0 if sx > float(os.environ.get('LASH_END', .78)) else int(round(k * (1 - float(os.environ.get('LASH_ENDTHIN', .5)) * sx)))) if up else (k if rng.uniform() < .6 else 0)      # no lashes on the last ~2 mm at each corner (they sat loose on the lid skin), fewer toward it
    if up and k and (c0[0] - E[0]) * np.sign(E[0]) > .003 and rng.uniform() < .6: k += 1      # denser toward the outer third, as in his reference
    for _ in range(k):
        j = rng.normal(0, 1, 3); j -= dr * (j @ dr); j /= np.linalg.norm(j); d1 = dr + j * np.tan(np.radians(rng.normal(0, 3))); d1 /= np.linalg.norm(d1)
        root = c0 + ax * rng.uniform(-hw, hw) + dr * 0.0002; out.append(root + d1 * L * rng.uniform(.7, 1.0) * u6); n['upper' if up else 'lower'] += 1
STR = np.array(out)
STR[:, :, 1] -= float(os.environ.get('LASH_FWD', 0)); STR[:, :, 2] -= float(os.environ.get('LASH_DROP', 0))      # roots a little below the lid margin, so Unreal attaches them to the margin and not to the brow fold that overlaps it (strands attached to the fold stayed behind in a blink)
if os.environ.get('LASH_SNAP'):      # tried and not used: in Unreal it left more strands on the fold, not fewer      # roots sat ~1 mm off the skin (they come from the lash cards), so in Unreal a few strands attached to the brow fold instead of the lid and stayed behind in a blink: move each strand so its root is on the nearest skin point that travels with the lid in a blink
    from scipy.spatial import cKDTree
    c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; H = c_(np.load(os.environ['LASH_NEUTRAL'])['P_head_lod0_mesh'].astype(float))
    dz = (np.load('l3_eyes/_pose_b1.npz')['P_head_lod0_mesh'] - np.load('l3_eyes/_pose_b0.5.npz')['P_head_lod0_mesh'])[:, 1] / 100; nb = cKDTree(H).query_ball_point(STR[:, 0], .004); mv = np.zeros((len(STR), 3))
    for i_, q in enumerate(nb):
        q = np.array(q); q = q[dz[q] < .92 * dz[q].min()]; mv[i_] = H[q[np.argmin(np.linalg.norm(H[q] - STR[i_, 0], axis=1))]] - STR[i_, 0]
    mv[:, 0] = 0      # keep the spacing along the lid
    print('snap mm p50/max', np.percentile(np.linalg.norm(mv, axis=1) * 1000, [50, 100]).round(2)); kp = np.linalg.norm(mv, axis=1) < .0013; print('dropped far-from-lid', int((~kp).sum())); STR = (STR + mv[:, None])[kp]      # a root more than 1.3 mm from lid skin was on a card that floats off the lid
RAD = rng.uniform(.8, 1.2, len(STR)) * RU * 1e-6 * np.where(np.arange(len(STR)) >= 0, 1, 1)
if os.environ.get('LASH_CLEAR'):      # tried and not used: the flecks were not strands dipping into skin, and lifted strands stopped following the lid in a blink      # lashes dipped into the lid / brow-fold skin and showed as broken flecks: lift every point past the root to LASH_CLEAR m clear of the skin
    from scipy.spatial import cKDTree
    c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; F_ = np.load('l3_eyes/dna_fit54t_neutral.npz')['F_head_lod0_mesh']; H = c_(np.load(os.environ['LASH_NEUTRAL'])['P_head_lod0_mesh'].astype(float))
    fn = np.cross(H[F_[:, 1]] - H[F_[:, 0]], H[F_[:, 2]] - H[F_[:, 0]]); HN = np.zeros_like(H)
    for i_ in range(3): np.add.at(HN, F_[:, i_], fn)
    HN /= np.linalg.norm(HN, axis=1, keepdims=True) + 1e-12; tr = cKDTree(H); cl = float(os.environ['LASH_CLEAR']); n0 = 0
    for it in range(4):
        Q = STR[:, 1:].reshape(-1, 3); j_ = tr.query(Q)[1]; sd = ((Q - H[j_]) * HN[j_]).sum(1); w = np.linspace(.4, 1, STR.shape[1] - 1)[None].repeat(len(STR), 0).ravel() * cl; lift = np.clip(w - sd, 0, None)
        if it == 0: n0 = int((sd.reshape(len(STR), -1) < 0).any(1).sum())
        STR[:, 1:] += (lift[:, None] * HN[j_]).reshape(len(STR), -1, 3)
    print('strands that dipped into skin', n0, 'left', int((sd.reshape(len(STR), -1) < 0).any(1).sum()))
if os.environ.get('LASH_BLINKCLEAR'):      # closed eye: the lashes turned into the lower-lid skin and showed as broken pieces. Each strand is carried to the full-blink pose the way Unreal's attachment does it (rigidly with the skin triangle nearest its root, which turns as the lid closes), points inside the closed-eye skin are pushed out along the skin normal until they clear it by LASH_BLINKCLEAR m, and the result is carried back. Roots stay put.
    from scipy.spatial import cKDTree; c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; F_ = np.load('l3_eyes/dna_fit54t_neutral.npz')['F_head_lod0_mesh']
    H0, H1 = (c_(np.load(f'l3_eyes/_pose_{k_}.npz')['P_head_lod0_mesh'].astype(float)) for k_ in ('base', 'b1'))
    def frames(H):
        a_, b_, c2 = H[F_[:, 0]], H[F_[:, 1]], H[F_[:, 2]]; e1 = b_ - a_; e1 /= np.linalg.norm(e1, axis=1, keepdims=True) + 1e-12; n_ = np.cross(e1, c2 - a_); n_ /= np.linalg.norm(n_, axis=1, keepdims=True) + 1e-12; return (a_ + b_ + c2) / 3, np.stack([e1, np.cross(n_, e1), n_], 2)
    (C0, R0_), (C1, R1_) = frames(H0), frames(H1); ti = cKDTree(C0).query(STR[:, 0])[1]; Rt = R1_[ti] @ R0_[ti].transpose(0, 2, 1)      # per-strand rotation neutral -> blink
    fw = lambda S_: np.einsum('nij,npj->npi', Rt, S_ - C0[ti][:, None]) + C1[ti][:, None]; bk = lambda S_: np.einsum('nji,npj->npi', Rt, S_ - C1[ti][:, None]) + C0[ti][:, None]
    print('closed eye: lid turn deg (median, max)', np.degrees(np.arccos(np.clip((np.trace(Rt, axis1=1, axis2=2) - 1) / 2, -1, 1)))[[0]].round(0), np.degrees(np.arccos(np.clip((np.trace(Rt, axis1=1, axis2=2) - 1) / 2, -1, 1))).max().round(0))
    fn = np.cross(H1[F_[:, 1]] - H1[F_[:, 0]], H1[F_[:, 2]] - H1[F_[:, 0]]); HN = np.zeros_like(H1); [np.add.at(HN, F_[:, i_], fn) for i_ in range(3)]; HN /= np.linalg.norm(HN, axis=1, keepdims=True) + 1e-12; tr = cKDTree(H1); cl = float(os.environ['LASH_BLINKCLEAR']); S1 = fw(STR)
    for it in range(8):
        Q = S1[:, 1:].reshape(-1, 3); j_ = tr.query(Q)[1]; sd = ((Q - H1[j_]) * HN[j_]).sum(1)
        if it == 0: print('closed eye: strands inside the skin', int((sd.reshape(len(STR), -1) < 0).any(1).sum()), 'deepest mm', round(float(-sd.min() * 1000), 2))
        S1[:, 1:] += (np.clip(cl - sd, 0, 0.0006)[:, None] * HN[j_]).reshape(len(STR), -1, 3)
    print('closed eye: left inside', int((sd.reshape(len(STR), -1) < 0).any(1).sum())); STR = bk(S1)
np.savez('l5_groom/lash_groom.npz', STR=STR.astype(np.float32), RAD=RAD.astype(np.float32))
print(dict(n), 'len_mm_p50', round(float(np.median(np.linalg.norm(STR[:, -1] - STR[:, 0], axis=1)) * 1000), 1), 'root range', STR[:, 0].min(0).round(3), STR[:, 0].max(0).round(3))
