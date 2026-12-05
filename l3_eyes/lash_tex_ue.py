"""Fine lash alpha for Unreal: the original MetaHuman lash strands (not the 5 px thickened Blender map), widened by `wide` px and softened by a `blur` px gaussian so each lash is a thin hair.
Lower-lid cards (card centre below the eyeball centre) get their alpha scaled by `lo`, so with the material's alpha cut only the core of each lower lash survives: David's lower lashes are barely
visible in the capture, and full-strength lower cards read as inked strokes on the cheek. Writes l3_eyes/David_Eyelashes_UE.png. David's lashes are short and straight and read as a thin dark line on the upper lid, while the head's lash cards are long and curl up; the Unreal mesh is left as it is, so the cards are
shortened in the texture instead: alpha fades out beyond `keep` of each card's length (root = the card's vertices nearest the eyeball centre). usage: lash_tex_ue.py [wide=1] [blur=0.7] [lo=0.45] [keep=0.5]"""
import cv2, sys, numpy as np, collections
a = [float(x) for x in sys.argv[1:]]; wide, blur, lo, keep, gain = (a + [1, 0.7, 0.12, 0.6, 1.6][len(a):])      # gain: alpha multiplier after the blur, so a soft-edged lash is still solid along its core
A = cv2.imread('export/David_DCC_v4/David/Maps/Eyelashes_Color.png', cv2.IMREAD_UNCHANGED); al = A[..., 3]; H, W = al.shape; print('source strand alpha >127 %', round(float((al > 127).mean() * 100), 2))
if wide > 1: al = cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(wide), int(wide))))
if blur > 0: al = cv2.GaussianBlur(al, (0, 0), blur)
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, UV, M = g['V'].astype(float), g['T'], g['UV'], g['M']; F = np.where(M == 6)[0]; par = {}
def f(x):
    while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in T[F]:
    for b in t[1:]: par[f(int(b))] = f(int(t[0]))
mk = {True: np.zeros((H, W), np.uint8), False: np.zeros((H, W), np.uint8)}; n = collections.Counter(); tm = np.ones((H, W), np.float32); yy, xx = np.mgrid[:H, :W].astype(np.float32)
cards = collections.defaultdict(list)
for v in par: cards[f(v)].append(v)
info = {}
for c, vs in cards.items():
    vs = np.array(vs); P = V[vs]; E = V[np.unique(T[M == (3 if P[:, 0].mean() > 0 else 4)])].mean(0); d = np.linalg.norm(P - E, axis=1)
    info[c] = (bool(P[:, 2].mean() > E[2]), dict(zip(vs.tolist(), ((d - d.min()) / max(np.ptp(d), 1e-9)).tolist()))); n['upper' if info[c][0] else 'lower'] += 1
for fi in F:
    up, tv = info[f(int(T[fi][0]))]; q = np.stack([UV[fi][:, 0] * W, (1 - UV[fi][:, 1]) * H], 1); t3 = np.array([tv[int(v)] for v in T[fi]])
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(q).astype(np.int32)], 1); mk[up] |= m; x0, y0, x1, y1 = int(q[:, 0].min()) - 1, int(q[:, 1].min()) - 1, int(q[:, 0].max()) + 2, int(q[:, 1].max()) + 2; x0, y0 = max(x0, 0), max(y0, 0)
    co = np.linalg.lstsq(np.c_[q, np.ones(3)], t3, rcond=None)[0]; sub = m[y0:y1, x0:x1] > 0; tm[y0:y1, x0:x1][sub] = (xx[y0:y1, x0:x1] * co[0] + yy[y0:y1, x0:x1] * co[1] + co[2])[sub]      # root-to-tip coordinate, interpolated over the triangle
al = np.clip(al.astype(np.float32) * gain * (1 - np.clip((tm - (keep - .15)) / .25, 0, 1) ** 2), 0, 255).astype(np.uint8)
both = (mk[True] & mk[False]).sum(); print('cards', dict(n), 'uv texels upper/lower/shared', int(mk[True].sum()), int(mk[False].sum()), int(both))
lower_only = (mk[False] > 0) & (mk[True] == 0); al = np.where(lower_only, al * lo, al).astype(np.uint8)
A[..., 3] = al; cv2.imwrite('l3_eyes/David_Eyelashes_UE.png', A); print('alpha >127 %', round(float((al > 127).mean() * 100), 2))
