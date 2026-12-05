"""David's lashes, from the auto-fit lash cards (110 per eye). In the capture his upper lashes are short and straight and point forward and down over the top of the eye opening
(they form the dark band along the upper lid); the auto-fit cards curl up and away. Lower lashes are barely visible in the capture.
 - upper cards: turned about their root so they point `up_elev` degrees from horizontal (negative = down), length scaled by `up_len`
 - lower cards: length scaled by `lo_len`
 - alpha map: strands thickened by `thick` px (upper lashes read as a dense line)
Writes l3_eyes/lash_V.npz (idx = vertex indices in the head mesh, pos = new world positions, m) and l3_eyes/David_Eyelashes.png.
usage: make_lashes.py [up_elev=-20] [up_len=0.8] [lo_len=0.4] [thick=5]"""
import numpy as np, cv2, sys, collections, os
a = [float(x) for x in sys.argv[1:]]; up_elev, up_len, lo_len, thick = (a + [-20, 0.8, 0.4, 5][len(a):])
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'].astype(float), g['T'], g['M']
V0 = V; V = np.load('l3_eyes/V_lids.npy') if os.path.exists('l3_eyes/V_lids.npy') else V     # lid edit (make_lids.py), if present: its moved skin vertices are written out too
ec = collections.Counter()
for tri in T[M == 0]:
    for i, j in ((0, 1), (1, 2), (2, 0)): ec[tuple(sorted((int(tri[i]), int(tri[j]))))] += 1
bv = np.array(sorted({v for e, c in ec.items() if c == 1 for v in e}))
par = {}
def f(x):
    while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
    return x
for tri in T[M == 6]:
    r = f(int(tri[0]))
    for b in tri[1:]: par[f(int(b))] = r
cards = collections.defaultdict(list)
for v in par: cards[f(v)].append(v)
Vn = V.copy(); n = {'upper': 0, 'lower': 0}; el = []
for vs in cards.values():
    vs = np.array(vs); P = V[vs]; sx = np.sign(P[:, 0].mean()); E = V[np.unique(T[M == (3 if sx > 0 else 4)])].mean(0)
    L = V[bv]; L = L[(np.abs(L[:, 0] - E[0]) < .022) & (np.abs(L[:, 2] - E[2]) < .014) & (L[:, 1] < -.095)]                     # this eye's lid-opening loop
    c0, c1 = L[np.argmin(L[:, 0])], L[np.argmax(L[:, 0])]; d = np.linalg.norm(P[:, None] - L[None], axis=2); dm = d.min(1); o = np.argsort(dm)
    root = P[o[:max(len(o) // 4, 2)]].mean(0); tip = P[o[-max(len(o) // 4, 2):]].mean(0); nl = L[d[o[0]].argmin()]
    E0 = V0[np.unique(T[M == (3 if sx > 0 else 4)])].mean(0); L0 = V0[bv]; L0 = L0[(np.abs(L0[:, 0] - E0[0]) < .022) & (np.abs(L0[:, 2] - E0[2]) < .014) & (L0[:, 1] < -.095)]   # upper/lower decided on the unedited mesh
    a0, a1 = L0[np.argmin(L0[:, 0])], L0[np.argmax(L0[:, 0])]; nl = L0[np.linalg.norm(V0[vs][:, None] - L0[None], axis=2).min(0).argmin()]
    upper = nl[2] > a0[2] + (a1[2] - a0[2]) * (nl[0] - a0[0]) / (a1[0] - a0[0]); v = tip - root; h = np.array([v[0], v[1], 0]); hn = np.linalg.norm(h)
    sroot = (V0[vs][:, 0].mean() - a0[0]) / (a1[0] - a0[0]); cs = 0.25 + 0.75 * np.clip(min(sroot, 1 - sroot) / 0.2, 0, 1)        # cards shrink towards the corners, where the lids close on them
    if upper and hn > 1e-5:
        e0 = np.arctan2(v[2], hn); th = np.radians(up_elev) - e0; ax = np.cross(h / hn, [0, 0, 1.0]); ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        Rm = np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K; Q = (P - root) @ Rm.T * up_len * cs + root
        vq = Q[o[-max(len(o) // 4, 2):]].mean(0) - root; el.append((np.degrees(e0), np.degrees(np.arctan2(vq[2], np.hypot(vq[0], vq[1])))))
    else: Q = (P - root) * (up_len if upper else lo_len) + root
    Vn[vs] = Q; n['upper' if upper else 'lower'] += 1
idx = np.union1d(np.unique(T[M == 6]), np.where(np.abs(Vn - V0).sum(1) > 1e-7)[0]); np.savez('l3_eyes/lash_V.npz', idx=idx, pos=Vn[idx]); el = np.array(el)
print('cards', n, 'upper elevation before/after (median deg)', np.median(el, 0).round(1), 'max vertex move mm', (np.linalg.norm(Vn - V, axis=1).max() * 1000).round(1))
A = cv2.imread('export/David_DCC_v4/David/Maps/Eyelashes_Color.png', cv2.IMREAD_UNCHANGED)
if thick > 1: A[..., 3] = cv2.dilate(A[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(thick), int(thick))))
cv2.imwrite('l3_eyes/David_Eyelashes.png', A); print('alpha coverage %', round(float((A[..., 3] > 127).mean() * 100), 1))
