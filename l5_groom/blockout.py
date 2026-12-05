"""Hair block-out: one solid shell over the scalp that fixes silhouette, volume and sweep before any locks exist (the first step of every game hair workflow).
Shell = scalp vertex + normal * thickness + lift at the front + sideways shift (sweep to his left, +x). Thickness is designed from the four photos:
full on top and at the upper-side corners (boxy, wider than the forehead), full down the back, fading to nothing at temple, ear and nape.
usage: blockout.py [out=l5_groom/hair_block.npz] [top_mm=28] [sweep_mm=14]   -> V, F (triangles), plus per-vertex T (mm), root P, flow direction D"""
import numpy as np, sys, json, importlib.util
a = sys.argv; OUT = a[1] if len(a) > 1 else 'l5_groom/hair_block.npz'; TOP = float(a[2]) if len(a) > 2 else 28; SWP = float(a[3]) if len(a) > 3 else 14
HL = ([0, 30, 50, 62, 68, 73, 84, 90, 108, 118, 140, 180], [1.697, 1.695, 1.675, 1.640, 1.615, 1.606, 1.600, 1.604, 1.628, 1.586, 1.562, 1.552])       # hairline height vs azimuth (front from capture, rest from photos); same table as hair.py
FULL = ([0, 45, 70, 90, 110, 140, 180], [1.700, 1.685, 1.632, 1.630, 1.627, 1.608, 1.591])
SIDE = ([-.040, -.028, -.012, .004, .018, .032, .048, .065, .080], [0.0, 0.4, 0.9, 1.8, 3.2, 6.5, 12.5, 20.5, 27.5])      # the solid hair stops about 1 cm below FULL; under that the fade is skin-texture darkening (hair.py)      # thickness mm vs height relative to FULL (fade)
def sstep(x, a_, b_): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'].astype(float), g['T'], g['M']; Ts = T[M == 0]
_, first, winv = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); V = V[first]; Ts = winv.ravel()[Ts]      # weld UV-seam duplicates (else a crack down the back)
Ts = Ts[(V[Ts][:, :, 2] > 1.52).any(1)]
for _ in range(2):      # midpoint subdivision of the scalp area for a smoother shell
    e = np.sort(np.concatenate([Ts[:, [0, 1]], Ts[:, [1, 2]], Ts[:, [2, 0]]]), 1); ue, ei = np.unique(e, axis=0, return_inverse=True); ei = ei.ravel() + len(V); V = np.vstack([V, V[ue].mean(1)]); n_ = len(Ts); m01, m12, m20 = ei[:n_], ei[n_:2 * n_], ei[2 * n_:]
    Ts = np.concatenate([np.c_[Ts[:, 0], m01, m20], np.c_[Ts[:, 1], m12, m01], np.c_[Ts[:, 2], m20, m12], np.c_[m01, m12, m20]])
fn = np.cross(V[Ts[:, 1]] - V[Ts[:, 0]], V[Ts[:, 2]] - V[Ts[:, 0]]); vn = np.zeros_like(V)
for j in range(3): np.add.at(vn, Ts[:, j], fn)
vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
az = np.abs(np.degrees(np.arctan2(V[:, 0], -(V[:, 1] + 0.02)))); h = V[:, 2] - np.interp(az, *HL); upw = sstep(vn[:, 2], 0.0, 0.6); fr = np.clip((-V[:, 1] - 0.02) / 0.08, 0, 1); f = 1 - sstep(az, 25, 45); crown = sstep(V[:, 1], 0.0, 0.05)
rel = V[:, 2] - np.interp(az, *FULL); rel = np.where(rel > 0, rel * (1 - 0.3 * sstep(az, 50, 72) - 0.1 * sstep(az, 105, 145)), rel)      # back: the grade from stubble to full length is spread over 1.7x the height (his back photo blends gradually; ours stepped)
th = np.interp(rel, *SIDE) * (1 - upw) + (TOP + 10 * fr) * upw; th = np.maximum(th, f * 34 * sstep(h, 0, 0.010)) * sstep(h, 0, 0.012 + 0.006 * sstep(az, 45, 60) * (1 - sstep(az, 84, 95))) * (1 + 0.18 * upw * np.clip(-V[:, 0] / 0.06, -1, 1) * (1 - crown))      # taller on his right, lower on his left (front photo)
th = th * (1 - (1 - (0.1 + 0.9 * sstep(az - np.interp(V[:, 2], [1.606, 1.615, 1.640, 1.675, 1.690], [73, 68, 62, 50, 45]), 0, 24))) * (1 - upw) * (az < 95) * (V[:, 2] < 1.69))      # temple feather, as hair.py
th = np.maximum(th, (1.0 + 1.6 * sstep(V[:, 2], 1.612, 1.65)) * sstep(az, 50, 70) * (1 - sstep(az, 84, 92)) * sstep(h, 0.0, 0.010) * sstep(az - np.interp(V[:, 2], [1.606, 1.615, 1.640, 1.675], [73, 68, 62, 50]), 0, 16) * (1 - upw) * (V[:, 2] < 1.67))      # side-front stubble, as hair.py
ok = (h > 0) & ~((np.abs(V[:, 0]) > 0.085) & (V[:, 2] < 1.64) & (az > 86)) & (V[:, 2] > 1.53); th = np.where(ok, th, 0)
nb = [[] for _ in V]
for t in Ts:
    for i in range(3): nb[t[i]] += [t[(i + 1) % 3], t[(i + 2) % 3]]
used = np.unique(Ts); 
for _ in range(20):      # smooth the thickness over the mesh (blobby solid), keeping zero where there is no hair
    th2 = th.copy()
    for i in used:
        if nb[i]: th2[i] = 0.5 * th[i] + 0.5 * th[nb[i]].mean()
    th = np.where(ok, th2, 0)
up = np.array([0, 0, 1.0]); SW = np.array([1.0, 0, 0]); w = sstep(th, 4, 20)
lift = (f * fr * 0.024)[:, None] * up; sweep = (SWP / 1000 * (0.6 + 0.6 * fr) * upw * (1 - crown) * w)[:, None] * SW
back = (crown * w * 0.006)[:, None] * np.array([0, 0, -1.0])      # crown and back lie down
fu = (0.55 * f * fr)[:, None]; S = V + (vn * (1 - fu) + up * fu) * (th / 1000)[:, None]      # the front rises more than it juts forward + lift + sweep + back
D = sweep + lift + vn * 0.004 + (crown * w * 0.012)[:, None] * np.array([0, 0.3, -1.0]); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-12      # flow direction for the locks
keep = (th[Ts] > 0.4).all(1); F = Ts[keep]; u, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 3)
np.savez(OUT, V=S[u], F=F, T=th[u], P=V[u], D=D[u], N=vn[u])
rep = dict(verts=int(len(u)), tris=int(len(F)), thick_mm_p50_max=[round(float(np.median(th[u])), 1), round(float(th.max()), 1)], top_z_m=round(float(S[u][:, 2].max()), 3), x_range_m=[round(float(S[u][:, 0].min()), 3), round(float(S[u][:, 0].max()), 3)], y_range_m=[round(float(S[u][:, 1].min()), 3), round(float(S[u][:, 1].max()), 3)]); print(rep)
