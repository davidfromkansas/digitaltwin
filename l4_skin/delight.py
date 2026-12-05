"""Separate skin colour (albedo) from lighting in the per-view capture samples.
Model: sample(texel, view) = albedo(texel) * shade_view(normal) + shine_view(mirror direction) [white], shade = 2nd-order spherical harmonics per view and channel (the head turns in the room, so
each view has its own lighting in head space). Alternates: fit each view's lighting given albedo, then albedo = highlight-rejecting mean of sample/shade.
The albedo/lighting brightness split is pinned by keeping the albedo's median equal to the capture's median colour (assumes the phone's white balance is right:
the wall behind him reads near-neutral, BGR 205/210/215).
usage: delight.py <stack.npz> <out_stack.npz> [iters=4]"""
import sys, numpy as np
sys.path.insert(0, 'l4_skin'); import common as cm
src, dst = sys.argv[1], sys.argv[2]; it = int(sys.argv[3]) if len(sys.argv) > 3 else 4
S = int(src.split("_")[-1].split(".")[0]); g = np.load("l4_skin/texel_geo_%d.npz" % S); st = np.load(src); idx = st["idx"]; C = st["C"].astype(np.float32);   # fitted on the gamma-encoded values: a linear-light fit was tried and was far worse (c6: region dE 11.3 against 2.1)
Wt = st["W"].astype(np.float32); N = g["N"][idx]; n, nv = Wt.shape
x, y, z = N.T; B = np.stack([np.ones(n), x, y, z, x * y, y * z, x * z, x * x - y * y, 3 * z * z - 1], 1).astype(np.float32)
vis = Wt > 0.05; lum = C.mean(2)
# face-skin texels only drive the lighting fit: mid-bright, not hair/shirt/lips-dark
m0 = (lum * Wt).sum(1) / np.maximum(Wt.sum(1), 1e-6); ok = (m0 > 95) & (g["ys"][idx] < 0.69 * S) & (g["xs"][idx] > 0.2 * S) & (g["xs"][idx] < 0.8 * S)
alb = np.repeat(np.median(C[ok][vis[ok]], 0)[None], n, 0).astype(np.float32); target = alb[0].copy(); print("capture median skin BGR", np.round(target, 1))
rng = np.random.default_rng(0); shade = np.ones((n, nv, 3), np.float32); spec = np.zeros((n, nv), np.float32); X = g['X'][idx]; BR = [None] * nv
for k in range(it):
    for j in range(nv):
        s = np.nonzero(ok & (Wt[:, j] > 0.3))[0]
        if len(s) < 5000: continue
        s = rng.choice(s, min(len(s), 150000), replace=False)
        if BR[j] is None: BR[j] = cm.sh_basis(cm.refl(st["sel"][j], X, N)).astype(np.float16)
        Br = BR[j].astype(np.float32); cd, cs = cm.fit_light2(C[s, j], alb[s], B[s], Br[s], use_shine=k > 0); a_, b_ = cm.shade2(cd, cs, B, Br); shade[:, j] = a_; spec[:, j] = b_[:, 0]
    A = np.clip(C - spec[:, :, None], 0, 255) / shade; L = A.mean(2); o = np.argsort(np.where(vis, L, 1e9), 1); Ws = np.take_along_axis(Wt, o, 1); cw = np.cumsum(Ws, 1); kp = (cw - Ws) < 0.7 * cw[:, -1:]; keep = np.zeros_like(kp); np.put_along_axis(keep, o, kp, 1)
    W2 = Wt * keep; alb = (A * W2[:, :, None]).sum(1) / np.maximum(W2.sum(1), 1e-6)[:, None]
    alb *= (target / np.median(alb[ok], 0))[None]
    res = np.abs(C - alb[:, None] * shade - spec[:, :, None]).mean(2); print("iter", k, "median abs residual", round(float(np.median(res[ok][vis[ok]])), 2), "shade range p1/p99", np.round(np.percentile(shade[ok][vis[ok]], [1, 99]), 2), "shine p50/p99", np.round(np.percentile(spec[ok][vis[ok]], [50, 99]), 1))
A = np.clip(np.clip(C - spec[:, :, None], 0, 255) / shade * (target / np.median(alb[ok], 0))[None, None], 0, 255).astype(np.uint8)
np.savez(dst, idx=idx, C=A, W=st["W"], yaw=st["yaw"], sel=st["sel"]); np.save(dst.replace(".npz", "_shade.npy"), shade.astype(np.float16))
