"""Mark skin vertices inside cavities (nostrils, mouth bag): a ray along the base normal hits the skin again within 12 mm.
Writes l1_fit/cavity_mask.npy (bool per vertex) + debug image."""
import numpy as np, cv2
b = np.load("l1_fit/base.npz"); V, N, F, FM = b["V"], b["N"], b["F"], b["FM"]; Fs = F[FM == 0]; n = len(V)
bl = np.load("l1_fit/fit.npz")["lm_idx"]; skin = np.zeros(n, bool); skin[np.unique(Fs)] = True
cen = [(V[bl[1]], 0.035), (V[bl[[13, 14]]].mean(0), 0.05)]
reg = np.zeros(n, bool)
for c, r in cen: reg |= np.linalg.norm(V - c, axis=1) < r
reg &= skin; tri = Fs[reg[Fs].any(1)]; A, B, C = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]; e1, e2 = B - A, C - A
mask = np.zeros(n, bool); idx = np.where(reg)[0]
for s in range(0, len(idx), 200):
    i = idx[s:s + 200]; O = (V[i] + N[i] * 0.0003)[:, None]; D = N[i][:, None]
    h = np.cross(D, e2[None]); a = (e1[None] * h).sum(-1); ok = np.abs(a) > 1e-14; f = 1.0 / np.where(ok, a, 1); sv = O - A[None]
    u = f * (sv * h).sum(-1); q = np.cross(sv, e1[None]); v = f * (D * q).sum(-1); t = f * (e2[None] * q).sum(-1)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.0002) & (t < 0.012)
    hit &= ~(tri[None] == i[:, None, None]).any(-1); mask[i] = hit.any(1)
np.save("l1_fit/cavity_mask.npy", mask); print("region verts", len(idx), "cavity verts", int(mask.sum()))
im = np.full((600, 600, 3), 255, np.uint8); c = V[bl[2]]
for m, col in ((reg & ~mask, (200, 200, 200)), (mask, (0, 0, 255))):
    p = V[m & (N[:, 1] < 0.2) | (m & mask)]; u = ((p[:, 0] - c[0]) * 6000 + 300).astype(int); w = (300 - (p[:, 2] - c[2]) * 6000).astype(int); k = (u >= 0) & (u < 600) & (w >= 0) & (w < 600); im[w[k], u[k]] = col
cv2.imwrite("l1_fit/cavmask_dbg.jpg", im)
