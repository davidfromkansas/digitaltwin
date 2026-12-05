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
    if k == "P_head_lod0_mesh" and P["L"].get("crease_membrane", 0):      # smooth upper lid. In cross-section the base mesh brings the brow skin down to a lip, runs ~1.2 mm up behind it (a pocket) and comes back out as the lid: that slit is the eyelid crease. The lip, pocket and emerging lid strip (found on the unedited mesh: facing backward or hidden from the front, plus N rings) are re-laid as a harmonic membrane between the brow skin above and the lid margin below, so the fold is gone by construction.
        import scipy.sparse as sp_, scipy.sparse.linalg as spl_
        Fh = d["F_head_lod0_mesh"]; nfill = 0; ed_ = np.unique(np.sort(np.r_[Fh[:, [0, 1]], Fh[:, [1, 2]], Fh[:, [2, 0]]], 1), axis=0)
        A_ = sp_.coo_matrix((np.ones(len(ed_)), (ed_[:, 0], ed_[:, 1])), shape=(len(X), len(X))); A_ = (A_ + A_.T).tocsr()
        fn = np.cross(X0[Fh[:, 1]] - X0[Fh[:, 0]], X0[Fh[:, 2]] - X0[Fh[:, 0]]); N0 = np.zeros_like(X0)
        for j in range(3): np.add.at(N0, Fh[:, j], fn)
        N0 /= np.linalg.norm(N0, axis=1)[:, None] + 1e-12; sgn = np.sign(np.median(N0[(np.abs(X0[:, 0]) < 1) & (X0[:, 2] > np.percentile(X0[:, 2], 99)), 2]))
        for s, e in eyes.items():
            dy = X0[:, 1] - e["c"][1]; dx = X0[:, 0] - e["c"][0]; box = (X0[:, 0] * s > 0) & (np.abs(dx) < 2.4) & (dy > -1.2) & (dy < 2.0)
            fs = Fh[box[Fh].all(1)]; h_ = 0.006; ox, oy = e["c"][0] - 2.4, e["c"][1] - 1.2; W_, H_ = int(4.8 / h_) + 1, int(3.2 / h_) + 1; zb = np.full((H_, W_), -1e9)
            for t in fs:      # front-view depth buffer of the unedited mesh
                p = X0[t]; u0, u1 = int((p[:, 0].min() - ox) / h_), int((p[:, 0].max() - ox) / h_) + 1; v0, v1 = int((p[:, 1].min() - oy) / h_), int((p[:, 1].max() - oy) / h_) + 1
                gx, gy = np.meshgrid(ox + h_ * np.arange(max(u0, 0), min(u1, W_ - 1) + 1), oy + h_ * np.arange(max(v0, 0), min(v1, H_ - 1) + 1))
                den = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
                if abs(den) < 1e-12 or not gx.size: continue
                l0 = ((p[1, 1] - p[2, 1]) * (gx - p[2, 0]) + (p[2, 0] - p[1, 0]) * (gy - p[2, 1])) / den; l1 = ((p[2, 1] - p[0, 1]) * (gx - p[2, 0]) + (p[0, 0] - p[2, 0]) * (gy - p[2, 1])) / den; l2 = 1 - l0 - l1
                ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6); z_ = l0 * p[0, 2] + l1 * p[1, 2] + l2 * p[2, 2]
                sl = (slice(max(v0, 0), min(v1, H_ - 1) + 1), slice(max(u0, 0), min(u1, W_ - 1) + 1)); zb[sl] = np.where(ins, np.maximum(zb[sl], z_), zb[sl])
            vi = np.where(box)[0]; pu = np.clip(((X0[vi, 0] - ox) / h_).round().astype(int), 0, W_ - 1); pv = np.clip(((X0[vi, 1] - oy) / h_).round().astype(int), 0, H_ - 1)
            gp = np.zeros(len(X)); gp[vi] = zb[pv, pu] - X0[vi, 2]; hidn = (gp > 0.03) & (gp < P["L"].get("mem_gap", 0.16)); deep = gp >= P["L"].get("mem_gap", 0.16); inner = np.linalg.norm(X0 - e["c"], axis=1) < P["L"].get("crease_r", 1.38)
            zone = box & ~inner & (dy > P["L"].get("mem_y0", 0.15)) & (dy < 1.6) & (np.abs(dx) < P["L"].get("mem_x", 2.2))
            r1 = int((e["c"][1] + 1.6 - oy) / h_); r0 = int((e["c"][1] + 0.15 - oy) / h_); col = zb[r0:r1 + 1][::-1]; st = col[:-1] - col[1:]      # lip of the fold per front-view column: scanning down from the brow, the first place the visible surface steps back by 0.2-1.2 mm (brow-skin lip onto the lid strip under it); a larger first step is the lid margin onto the eyeball = no fold in that column
            big = st > P["L"].get("lip_min", 0.02); first = np.where(big.any(0), big.argmax(0), -1); stf = st[np.clip(first, 0, None), np.arange(W_)]
            ylc = np.where((first >= 0) & (stf < P["L"].get("lip_max", 0.12)), (r1 - first) * h_ + oy - e["c"][1], np.nan); rep[f"lip_cols_{'L' if s > 0 else 'R'}"] = int(np.isfinite(ylc).sum())
            ok_ = np.isfinite(ylc); ylc = np.interp(np.arange(W_), np.where(ok_)[0], ylc[ok_]); ylc = np.array([np.median(ylc[max(0, q - 12):q + 13]) for q in range(W_)]); span = np.zeros(W_, bool); span[np.where(ok_)[0].min():np.where(ok_)[0].max() + 1] = True
            yl = np.full(len(X), 9.0); yl[vi] = np.where(span[pu], ylc[pu], 9.0); pk = zone & hidn & (dy > yl - 0.01)
            zl = np.full(len(X), -9.0); rr = np.clip(((yl[vi] + 0.012 + e["c"][1] - oy) / h_).astype(int), 0, H_ - 1); zl[vi] = zb[rr, pu]      # depth of the lip in each vertex's column
            pk |= zone & deep & (gp < P["L"].get("mem_gap2", 0.35)) & (dy > yl) & (np.linalg.norm(X0 - e["c"], axis=1) > P["L"].get("mem_r", 1.53)); core = int(pk.sum())
            for _ in range(int(P["L"].get("mem_rings", 3))): pk = pk | ((A_ @ pk.astype(float) > 0) & box & ~inner & ~deep & ((dy > yl - 0.005) | ((N0[:, 2] * sgn > 0.3) & (gp < 0.03) & (X0[:, 2] > zl - 0.12) & (dy > yl - P["L"].get("mem_below", 0.03)))))
            if s > 0 or 1: np.savez(f'l3_eyes/_mem_dbg_{int(s > 0)}.npz', pk=pk, deep=deep, hidn=hidn, inner=inner, gp=gp, yl=yl, dy=dy)
            fi = np.where(pk)[0]; an = np.where((A_ @ pk.astype(float) > 0) & ~pk)[0]; bxi = np.where(box)[0]; We = sp_.coo_matrix((np.linalg.norm(X0[ed_[:, 0]] - X0[ed_[:, 1]], axis=1), (ed_[:, 0], ed_[:, 1])), shape=(len(X), len(X))).tocsr()[bxi][:, bxi]
            from scipy.sparse.csgraph import dijkstra
            gd = np.full(len(X), 99.0); gd[bxi] = dijkstra(We, directed=False, indices=np.where((dy[bxi] > 1.7) & (dy[bxi] < 1.9))[0], min_only=True)      # distance along the skin from the brow: grows monotonically down the brow skin, round the lip, through the pocket and out onto the lid, so it orders the two fixed rings without relying on height
            gf = np.asarray((A_[an][:, fi] @ gd[fi])).ravel() / np.maximum(np.asarray(A_[an][:, fi].sum(1)).ravel(), 1); top = an[gd[an] < gf]; bot = an[gd[an] >= gf]      # fixed skin ring above the fold (brow side) and below it (lid strip above the lashes)
            def hops(src):
                dist = np.full(len(X), 99.0); dist[src] = 0; cur = np.zeros(len(X)); cur[src] = 1
                for n_ in range(1, 30):
                    nx = (A_ @ cur > 0) & pk & (dist > 98)
                    if not nx.any(): break
                    dist[nx] = n_; cur = nx.astype(float)
                return dist
            dT, dB = hops(top), hops(bot); Lp = sp_.diags(np.asarray(A_.sum(1)).ravel()) - A_; bv = np.zeros(len(X)); bv[top] = 1; bi = np.where(~pk)[0]
            t_ = np.clip(spl_.spsolve(Lp[fi][:, fi].tocsc(), -(Lp[fi][:, bi] @ bv[bi])), 0, 1) if P["L"].get("mem_harm", 1) else dB[fi] / np.maximum(dT[fi] + dB[fi], 1)      # 0 at the lid strip, 1 at the brow skin, harmonic in between: smooth and monotonic along the fold
            sg = P["L"].get("mem_sx", 0.12)
            def loc(a):      # anchor ring position as a smooth function of x
                w = np.exp(-0.5 * ((X[fi, 0][:, None] - X[a, 0][None]) / sg) ** 2) + 1e-9; return (w @ X[a, 1:]) / w.sum(1)[:, None]
            lo, hi = loc(bot), loc(top); X[fi, 1:] = lo + t_[:, None] * (hi - lo)      # every fold vertex goes onto the straight bridge between the two rings, at its hop fraction; x is kept so the skin texture does not slide sideways
            dg = np.asarray(A_.sum(1)).ravel(); pw = pk.copy()
            for _ in range(int(P["L"].get("mem_rings_top", 5))): pw = pw | ((A_ @ pw.astype(float) > 0) & box & ~inner & ~deep & (gp < 0.03) & (dy > yl + 0.03) & (dy < 1.5))      # then the bridge and the brow skin above it are relaxed together, so the lid leaves the brow as a long ramp and not a shelf
            fw = np.where(pw)[0]
            for _ in range(int(P["L"].get("mem_smooth", 8))): X[fw, 1:] = 0.5 * X[fw, 1:] + 0.5 * ((A_ @ X)[fw, 1:] / dg[fw, None])
            nfill += len(fw); rep[f"mem_core_{'L' if s > 0 else 'R'}"] = core
        rep["crease_fill_verts"] = nfill
    out[k] = X.astype(np.float32)
    if "lod0" in k: m = np.linalg.norm(X - X0, axis=1) * 10; rep[k[2:]] = dict(moved=int((m > 0.05).sum()), mm_p95_max=np.round([np.percentile(m[m > 0.05], 95) if (m > 0.05).any() else 0, m.max()], 2).tolist())
np.savez_compressed(dst, **out); print(json.dumps(rep, indent=0))
