"""Upper lashes as a continuous dark band: strand ribbons rooted on the smoothed lash line that tuck_rim.py writes (l3_eyes/lash_line.json), replacing the auto-fit lash cards,
which rendered as separate ragged hairs. In the capture David's upper lashes are short, straight, point forward and down over the eye and read as one dark line, heaviest from the side.
Each strand: root on the lash line just off the eyeball, direction = outward from the eye turned `elev` deg below horizontal, fanned sideways towards the nearer corner, with jitter;
length `length` mm in the middle, shorter towards the corners; a flat ribbon tapering to its tip. Inferred from 720 px video: strand count, length and thickness are judged, not measured.
Writes l3_eyes/lash_band.npz (V in m, world; F triangles). usage: make_lash_band.py [n=220] [length=5.5] [elev=-35] [width=0.16]"""
import numpy as np, json, sys
a = [float(x) for x in sys.argv[1:]]; n, length, elev, width = a + [220, 5.5, -35, 0.16][len(a):]; LL = json.load(open('l3_eyes/lash_line.json')); rng = np.random.default_rng(3); Vs, Fs = [], []
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V0 = g['V'].astype(float) * 1000; VL = np.load('l3_eyes/V_lids.npy') * 1000; sk = np.unique(g['T'][g['M'] == 0]); RZ, RO = {}, {}
for m, e in LL.items():      # lid-front skin per eye: upper-lid skin standing more than 0.8 mm off the eyeball (the tucked rim sits at 0.3 mm), in front of it
    a0, a1, C, rad = np.array(e['a0']), np.array(e['a1']), np.array(e['C']), e['rad']; s_ = (V0[sk, 0] - a0[0]) / (a1[0] - a0[0]); P = VL[sk]; dC = np.linalg.norm(P - C, axis=1)
    k = (s_ > 0.03) & (s_ < 0.97) & (dC > rad + 0.8) & (dC < rad + 6) & (P[:, 1] < C[1]) & (P[:, 2] > np.polyval(e['pf'], s_) - 0.5) & (P[:, 2] < np.polyval(e['pf'], s_) + 6); bs = np.linspace(0.03, 0.97, 20); bc, bz, bo = [], [], []
    for b0, b1 in zip(bs[:-1], bs[1:]):
        kk = k & (s_ >= b0) & (s_ < b1)
        if kk.sum() >= 2: o = np.argsort(P[kk, 2])[:2]; bc.append((b0 + b1) / 2); bz.append(P[kk][o, 2].mean()); bo.append(dC[kk][o].mean() - rad)
    RZ[m] = np.polyfit(bc, bz, 4); RO[m] = np.polyfit(bc, bo, 2); print('eye', m, 'lid-front verts', int(k.sum()), 'bins', len(bc), 'edge above lash line mm', (np.array(bz) - np.polyval(e['pf'], bc)).round(1).tolist(), 'off eyeball mm', np.round(bo, 1).tolist())
for m, e in LL.items():
    a0, a1, C, rad = np.array(e['a0']), np.array(e['a1']), np.array(e['C']), e['rad']
    for s in np.sort(rng.uniform(0.10, 0.92, int(n))):
        x = a0[0] + s * (a1[0] - a0[0]); z = np.polyval(e['pf'], s); q = np.array([x - C[0], 0, z - C[2]]); q[1] = -np.sqrt(max(rad ** 2 - q[0] ** 2 - q[2] ** 2, 1.0)); rn = q / np.linalg.norm(q); zr = np.polyval(RZ[m], s); q2 = np.array([x - C[0], 0, zr - C[2]]); ro = rad + np.polyval(RO[m], s); q2[1] = -np.sqrt(max(ro ** 2 - q2[0] ** 2 - q2[2] ** 2, 1.0)); root = C + q2 + rn * rng.uniform(-0.2, 0.3) + np.array([0, 0, rng.uniform(-0.5, 0.1)])      # root: the visible lid edge (lowest lid-front skin, smoothed along the eye), not the eyeball surface
        h = np.array([rn[0], rn[1], 0]); h /= np.linalg.norm(h); lat = np.array([1.0, 0, 0]) * np.sign(a1[0] - a0[0]); el = np.radians(elev + rng.normal(0, 7)); fan = (s - 0.5) * 0.5 + rng.normal(0, 0.12)
        d = np.cos(el) * (h + fan * lat) + np.array([0, 0, np.sin(el)]); d /= np.linalg.norm(d); L = length * (0.45 + 0.55 * np.clip(min(s, 1 - s) / 0.25, 0, 1)) * rng.uniform(0.75, 1.1)
        wv = np.cross(d, [0, 1.0, 0]); wv /= np.linalg.norm(wv); b = len(Vs)
        for j, (t, wf) in enumerate(((0, 1), (0.5, 0.8), (1, 0.15))):
            p = root + d * L * t + np.array([0, 0, -0.5]) * t * t; Vs += [p - wv * width * wf / 2, p + wv * width * wf / 2]
        for j in range(2): Fs += [[b + 2 * j, b + 2 * j + 1, b + 2 * j + 3], [b + 2 * j, b + 2 * j + 3, b + 2 * j + 2]]
np.savez('l3_eyes/lash_band.npz', V=np.array(Vs) / 1000, F=np.array(Fs)); print('strands', len(Fs) // 4, 'verts', len(Vs))
