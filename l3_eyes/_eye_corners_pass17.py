"""Eye-corner reshape toward David's reference (attachments/.../IMG_5553.jpeg), as a smooth position field applied to every
mesh and LOD of the neutral DNA (head, lid shadow shell, tear line, caruncle, lash cards) so the layers stay together.
 inner corner: shorter and a little higher -> a small rounded notch rather than a long glossy wedge running toward the nose
 outer corner: the last few mm of the opening close to a slim taper, the corner sits slightly higher, the upper lid comes
               down over the end of the lower lid; the tear line is tucked behind the skin at both ends
Vertices near the eyeball keep the clearance from it they had before, so lids neither sink into the eye nor lift off it.
usage: python l3_eyes/eye_corners.py [in.npz] [out.npz]   (npz from gates/rl_eyecorner.py dump; write back with ... apply)"""
import sys, json, numpy as np
from scipy.spatial import cKDTree
src = sys.argv[1] if len(sys.argv) > 1 else "l3_eyes/dna_fit54t_neutral.npz"; dst = sys.argv[2] if len(sys.argv) > 2 else "l3_eyes/dna_fit54u_neutral.npz"
P = json.load(open("l3_eyes/eye_corners.json"))
d = dict(np.load(src)); out = {}; rep = {}
g = lambda r, s: np.exp(-0.5 * (r / s) ** 2)
eyes = {}
for s, nm in ((1, "eyeLeft"), (-1, "eyeRight")):
    E = d[f"P_{nm}_lod0_mesh"].astype(float); c = (E.min(0) + E.max(0)) / 2; U = (E - c); R = np.linalg.norm(U, axis=1); tr = cKDTree(U / R[:, None])
    G = d["P_eyeEdge_lod0_mesh"].astype(float); G = G[G[:, 0] * s > 0]; ci = G[np.argmin(G[:, 0] * s)]; co = G[np.argmax(G[:, 0] * s)]
    mid = G[np.abs(G[:, 0] - c[0]) < 0.25]; eyes[s] = dict(low=mid[np.argmin(mid[:, 1])], c=c, R=R, tr=tr, ci=ci, co=co, edge=(E[:, 0] * s).min()); rep[nm] = dict(inner=ci.round(3).tolist(), outer=co.round(3).tolist(), globe_edge=round(float(eyes[s]["edge"]), 3))
def clear(X, e):
    u = X - e["c"]; r = np.linalg.norm(u, axis=1); _, i = e["tr"].query(u / np.maximum(r, 1e-9)[:, None]); return r - e["R"][i], u / np.maximum(r, 1e-9)[:, None]
for k, X0 in d.items():
    if not k.startswith("P_") or any(t in k for t in ("teeth", "saliva", "eyeLeft", "eyeRight")): continue
    X0 = X0.astype(float); X = X0.copy(); edge = "eyeEdge" in k
    for s, e in eyes.items():
        p = P["L" if s > 0 else "R"]; side = X0[:, 0] * s > 0
        wi = g(np.linalg.norm(X0 - e["ci"], axis=1), p["in_sigma"]) * side; wo = g(np.linalg.norm(X0 - e["co"], axis=1), p["out_sigma"]) * side
        D = np.zeros_like(X); D[:, 0] += s * p["in_short"] * wi; D[:, 1] += p["in_raise"] * wi
        yi = e["ci"][1] + 0.05; upi = X0[:, 1] > yi      # inner corner: the opening closes toward the tip and the upper lid skin folds down over the caruncle (small rounded notch, partly covered)
        D[:, 1] += wi * (-p.get("in_close", 0) * (X0[:, 1] - yi) - np.where(upi, p.get("in_drape", 0), 0)); D[:, 2] += wi * np.where(upi, p.get("in_fwd", 0), 0)
        D[:, 1] -= p.get("in_seal", 0) * g(np.linalg.norm(X0 - e["ci"], axis=1), p.get("in_seal_sigma", 0.2)) * side * (X0[:, 1] - yi)      # the last 2 mm of the tip close completely, so the opening ends in a blunt notch with a skin fold beyond it
        yc = e["co"][1]; up = X0[:, 1] > yc
        D[:, 1] += wo * (p["out_raise"] - p["out_close"] * (X0[:, 1] - yc) - np.where(up, p["out_drape"], 0)); D[:, 0] -= s * p["out_short"] * wo
        D[:, 2] += wo * np.where(up, p["out_fwd"], -p["out_fwd"])
        lm = e["low"]; Dl = np.zeros(len(X)); Dl += p.get("lowlid_fwd", 0) * g(np.linalg.norm((X0 - lm) * [0.6, 1, 1], axis=1), 0.5) * side * (X0[:, 1] < e["c"][1])      # lower lid brought forward where the cornea was showing through it
        dx_ = (X0[:, 0] - e["c"][0]) / p.get("lid_sigma_x", 0.9); dy_ = X0[:, 1] - e["c"][1]; fr_ = (X0[:, 2] > e["c"][2]) * side * np.exp(-0.5 * dx_ ** 2)      # hooded, narrow opening: the upper lid margin comes down over the top third of the iris and the lower lid rises to the iris edge; falls off sideways, quickly below the margin and slowly up to the brow, so the lid skin slides down as one smooth sheet with no fold above the margin
        D[:, 1] -= p.get("up_lower", 0) * fr_ * (dy_ > 0.1) * g(dy_ - 0.45, np.where(dy_ > 0.45, p.get("lid_sigma_up", 1.3), p.get("lid_sigma_y", 0.45))); D[:, 1] += p.get("low_raise", 0) * fr_ * (dy_ < -0.1) * g(dy_ + 0.45, p.get("lid_sigma_y", 0.45))
        if edge: D[:, 2] -= p["tuck"] * np.maximum(g(np.linalg.norm(X0 - e["ci"], axis=1), p["tuck_sigma"]), g(np.linalg.norm(X0 - e["co"], axis=1), p["tuck_sigma"])) * side
        w = np.maximum(np.maximum(wi, wo), fr_ * (dy_ > -1.2) * (dy_ < 3.2)); c0, _ = clear(X0, e); Xn = X0 + D; c1, u1 = clear(Xn, e)
        near = side & (w > 0.02) & (np.abs(c0) < 0.5) & (X0[:, 2] > e["c"][2]) & (not edge)
        Xn[near] += u1[near] * (c0[near] - c1[near])[:, None] * (np.clip(w[near] / 0.1, 0, 1) * np.clip((0.5 - np.abs(c0[near])) / 0.4, 0, 1))[:, None]      # keep the old clearance from the globe
        Xn[:, 2] += Dl
        X[side] = Xn[side]
    if k == "P_head_lod0_mesh" and P["L"].get("crease_fill", 0):      # smooth upper lid: the base mesh folds the brow skin down over a pocket above the lid margin, which reads as an eyelid crease. Pocket verts = hidden from the front but not part of the lid's inner surface; they are re-laid as a smooth membrane between the skin around them
        import scipy.sparse as sp_, scipy.sparse.linalg as spl_
        Fh = d["F_head_lod0_mesh"]; nfill = 0; ed_ = np.unique(np.sort(np.r_[Fh[:, [0, 1]], Fh[:, [1, 2]], Fh[:, [2, 0]]], 1), axis=0)
        A_ = sp_.coo_matrix((np.ones(len(ed_)), (ed_[:, 0], ed_[:, 1])), shape=(len(X), len(X))); A_ = (A_ + A_.T).tocsr()
        for s, e in [(s_, e_) for _ in range(2) for s_, e_ in eyes.items()]:
            dy = X[:, 1] - e["c"][1]; dx = X[:, 0] - e["c"][0]; box = (X[:, 0] * s > 0) & (np.abs(dx) < 2.4) & (dy > -1.2) & (dy < 2.0)
            fs = Fh[box[Fh].all(1)]; h_ = 0.006; ox, oy = e["c"][0] - 2.4, e["c"][1] - 1.2; W_, H_ = int(4.8 / h_) + 1, int(3.2 / h_) + 1; zb = np.full((H_, W_), -1e9)
            for t in fs:      # front-view depth buffer
                p = X[t]; u0, u1 = int((p[:, 0].min() - ox) / h_), int((p[:, 0].max() - ox) / h_) + 1; v0, v1 = int((p[:, 1].min() - oy) / h_), int((p[:, 1].max() - oy) / h_) + 1
                gx, gy = np.meshgrid(ox + h_ * np.arange(max(u0, 0), min(u1, W_ - 1) + 1), oy + h_ * np.arange(max(v0, 0), min(v1, H_ - 1) + 1))
                den = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
                if abs(den) < 1e-12 or not gx.size: continue
                l0 = ((p[1, 1] - p[2, 1]) * (gx - p[2, 0]) + (p[2, 0] - p[1, 0]) * (gy - p[2, 1])) / den; l1 = ((p[2, 1] - p[0, 1]) * (gx - p[2, 0]) + (p[0, 0] - p[2, 0]) * (gy - p[2, 1])) / den; l2 = 1 - l0 - l1
                ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6); z_ = l0 * p[0, 2] + l1 * p[1, 2] + l2 * p[2, 2]
                sl = (slice(max(v0, 0), min(v1, H_ - 1) + 1), slice(max(u0, 0), min(u1, W_ - 1) + 1)); zb[sl] = np.where(ins, np.maximum(zb[sl], z_), zb[sl])
            vi = np.where(box)[0]; pu = np.clip(((X[vi, 0] - ox) / h_).round().astype(int), 0, W_ - 1); pv = np.clip(((X[vi, 1] - oy) / h_).round().astype(int), 0, H_ - 1)
            hl = np.full((H_, W_), -1e9); r0, r1 = int((e["c"][1] + 0.05 - oy) / h_), int((e["c"][1] + 1.7 - oy) / h_)      # upper convex hull of the front-view depth along each column, from the lid margin lip up to the brow: anything below it is groove or pocket
            for u_ in range(W_):
                col = zb[r0:r1, u_] - e["c"][2]; ok = np.where(col > max(0.6, 0.75 * col.max()))[0]
                if len(ok) < 3: continue
                hull = []
                for q_ in ok:
                    while len(hull) >= 2 and (col[hull[-1]] - col[hull[-2]]) * (q_ - hull[-2]) <= (col[q_] - col[hull[-2]]) * (hull[-1] - hull[-2]): hull.pop()
                    hull.append(q_)
                hl[r0 + ok[0]:r0 + ok[-1] + 1, u_] = np.interp(np.arange(ok[0], ok[-1] + 1), hull, col[hull]) + e["c"][2]
            gap = np.zeros(len(X)); gap[vi] = hl[pv, pu] - X[vi, 2]; inner = np.linalg.norm(X - e["c"], axis=1) < P["L"].get("crease_r", 1.38)      # the lid's inner surface lies on the eyeball; the pocket sits further out
            pk = (gap > P["L"].get("crease_hid", 0.02)) & (gap < P["L"].get("crease_max", 0.3)) & ~inner & (dy > 0.1) & (dy < 1.6) & (np.abs(dx) < 2.2); hidn = np.zeros(len(X), bool); hidn[vi] = zb[pv, pu] - X[vi, 2] > 0.03      # folded-under pocket skin goes just beneath the bridged surface, visible groove skin onto it
            X[pk, 2] += P["L"]["crease_fill"] * (gap[pk] - 0.06 * hidn[pk]); free = pk
            hc = pk & hidn; vis_ = np.where(box & ~hidn & ~inner & (gap < 0.3))[0]      # close the slit: folded-under pocket verts are welded onto the nearest visible skin vertex (zero-area faces), so nothing is left between the brow skin and the lid margin to cast a line
            if hc.any() and P["L"].get("crease_weld", 1): X[hc] = X[vis_[cKDTree(X[vis_]).query(X[hc])[1]]]
            nfill += int(pk.sum()); rep[f"crease_free_{'L' if s > 0 else 'R'}"] = int(free.sum())
        rep["crease_fill_verts"] = nfill
    out[k] = X.astype(np.float32)
    if "lod0" in k: m = np.linalg.norm(X - X0, axis=1) * 10; rep[k[2:]] = dict(moved=int((m > 0.05).sum()), mm_p95_max=np.round([np.percentile(m[m > 0.05], 95) if (m > 0.05).any() else 0, m.max()], 2).tolist())
np.savez_compressed(dst, **out); print(json.dumps(rep, indent=0))
