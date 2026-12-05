"""Closed-eye lashes: Unreal carries each lash rigidly with the skin triangle nearest its root. Roots sit ~0.8 mm off the skin and neighbouring triangles turn 7-29 deg in a blink, so at full
blink the lashes landed in groups at different heights (broken look). Here each strand is shifted in the neutral pose so that, carried with its triangle to full blink, its root lies on one
smooth line along the lid (4th-order fit per eye, in height and depth), and its direction is turned part-way (DIRW) toward the local average closed direction. Verified by re-simulating.
W < 1 applies only that share of the shift (the full shift hid the open-eye lashes behind the brow fold).
usage: lash_blinkline.py [DIRW=0.6] [src=l5_groom/lash_groom_p53.npz] [W=1]  -> l5_groom/lash_groom.npz, export/take6_groom/_sim_blinkline.jpg (before above, after below)"""
import sys, numpy as np, cv2
from scipy.spatial import cKDTree
DIRW = float(sys.argv[1]) if len(sys.argv) > 1 else 0.6; SRC = sys.argv[2] if len(sys.argv) > 2 else 'l5_groom/lash_groom_p53.npz'
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100; F_ = np.load('l3_eyes/dna_fit54t_neutral.npz')['F_head_lod0_mesh']
H0, H1 = (c_(np.load(f'l3_eyes/_pose_{k}.npz')['P_head_lod0_mesh'].astype(float)) for k in ('base', 'b1'))
def frames(H):
    a, b, c = H[F_[:, 0]], H[F_[:, 1]], H[F_[:, 2]]; e1 = b - a; e1 /= np.linalg.norm(e1, axis=1, keepdims=True) + 1e-12; n = np.cross(e1, c - a); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; return (a + b + c) / 3, np.stack([e1, np.cross(n, e1), n], 2)
(C0, R0), (C1, R1) = frames(H0), frames(H1); tr = cKDTree(C0)
def carry(S):
    ti = tr.query(S[:, 0])[1]; Rt = R1[ti] @ R0[ti].transpose(0, 2, 1); return np.einsum('nij,npj->npi', Rt, S - C0[ti][:, None]) + C1[ti][:, None], Rt, ti
def draw(S1):
    im = np.full((330, 1400, 3), 200, np.uint8); m = S1[:, 0, 0] > 0; x0 = S1[m][:, :, 0].min(); z1 = S1[m][:, :, 2].max()
    for s in S1[m]: cv2.polylines(im, [np.c_[(s[:, 0] - x0) * 45000 + 50, (z1 - s[:, 2]) * 45000 + 80].astype(np.int32)], False, (0, 0, 0), 2)
    return im
g = np.load(SRC); S = g['STR'].astype(float).copy(); S1, _, t0 = carry(S); before = draw(S1); up = np.zeros(len(S), bool)
for sg in (-1, 1):
    e = np.where(np.sign(S[:, 0, 0]) == sg)[0]; z = S[e, 0, 2]; up[e[z > np.polyval(np.polyfit(S[e, 0, 0], z, 2), S[e, 0, 0]) - 0.0015]] = True
for it in range(4):
    S1, Rt, ti = carry(S); res = []
    for sg in (-1, 1):
        e = np.where((np.sign(S[:, 0, 0]) == sg) & up)[0]; x = S1[e, 0, 0]; tgt = S1[e, 0].copy()
        for ax in ((2,) if __import__('os').environ.get('BL_ZONLY') else (1, 2)):      # BL_ZONLY: correct the closed height only, not the depth
            c = np.polyfit(x, S1[e, 0, ax], 4); r = S1[e, 0, ax] - np.polyval(c, x); k = np.abs(r) < 2.5 * r.std(); c = np.polyfit(x[k], S1[e, 0, ax][k], 4); tgt[:, ax] = np.polyval(c, x)
        err = tgt - S1[e, 0]; res.append(np.abs(err[:, 2]).mean() * 1000); S[e] += np.einsum('nji,nj->ni', Rt[e], err)[:, None]
        if it == 3 and DIRW > 0:      # closed directions: turn toward the running average along the lid
            S1b = carry(S)[0]; d = S1b[e, -1] - S1b[e, 0]; L = np.linalg.norm(d, axis=1, keepdims=True); u = d / L; o = np.argsort(S1b[e, 0, 0]); ub = np.empty_like(u)
            ub[o] = np.stack([np.convolve(np.pad(u[o][:, a], 25, mode='edge'), np.ones(51) / 51, 'valid') for a in range(3)], 1); ub /= np.linalg.norm(ub, axis=1, keepdims=True)
            un = u + DIRW * (ub - u); un /= np.linalg.norm(un, axis=1, keepdims=True); t = np.linspace(0, 1, S.shape[1])[None, :, None]
            S1n = S1b[e, :1] + un[:, None] * L[:, None] * t; S[e] = np.einsum('nji,npj->npi', Rt[e], S1n - C1[ti[e]][:, None]) + C0[ti[e]][:, None]
    print('iter', it, 'closed root height error mm (mean abs), per eye', np.round(res, 3))
W = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; S = g['STR'] + W * (S - g['STR'])
S1, _, t1 = carry(S); mv = np.linalg.norm(S[:, 0] - g['STR'][:, 0], axis=1) * 1000
print('upper', int(up.sum()), 'of', len(S), '| neutral root moved mm p50/p95/max', np.percentile(mv, [50, 95, 100]).round(2), '| strands whose triangle changed', int((t0 != t1).sum()))
cv2.imwrite('export/take6_groom/_sim_blinkline.jpg', np.vstack([before, draw(S1)])); np.savez('l5_groom/lash_groom.npz', STR=S.astype(np.float32), RAD=g['RAD'])
