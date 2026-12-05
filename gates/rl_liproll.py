"""Upper-lip roll: bending of the visible skin between the lip line and the nose in each RigLogic pose. For every skin vertex
there, the offset from the average of its neighbours along the surface normal (mm; + = ridge, - = groove). A rolled lip shows
as a strong ridge next to a strong groove."""
import sys, json, numpy as np, scipy.sparse as sp
H = "head_lod0_mesh"
def roll(path, poses=("neutral", "smile", "pucker")):
    d = np.load(path); N = d[f"neutral__{H}"].astype(float); F = d[f"F__{H}"]; top = d["head_top_joint"]; n = len(N)
    ext = N.max(0) - N.min(0); up = int(np.argmax([ext[1], ext[2]])) + 1; fwd = 3 - up
    lip = np.array(["Lip" in t for t in top]); c = N[lip].mean(0); s = np.sign(N[lip, fwd].mean() - N[:, fwd].mean())
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
    A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)); A = (A + A.T).tocsr(); P_ = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    def vnorm(P):
        fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); vn = np.zeros_like(P)
        for k in range(3): np.add.at(vn, F[:, k], fn)
        return vn / (np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12)
    vn0 = vnorm(N); r = N - c
    # visible skin above the lip line, below the nostrils, between the mouth corners (+1 cm), facing forward
    reg = np.array([any(k in t for k in ("LipUpper", "LipCorner", "Nasolabial", "NoseL", "Cheek")) for t in top]) & (r[:, up] > 0.15) & (r[:, up] < 1.6) & (np.abs(r[:, 0]) < 3.6) & (s * vn0[:, fwd] > 0.35) & (s * r[:, fwd] > -1.2)
    out = {"n": int(reg.sum())}
    for p in poses:
        P = d[f"{p}__{H}"].astype(float); b = (((P - P_ @ P) * vnorm(P)).sum(1) * 10)[reg]
        out[p] = {"ridge_p95_mm": round(float(np.percentile(b, 95)), 3), "groove_p5_mm": round(float(np.percentile(b, 5)), 3), "rms_mm": round(float(np.sqrt((b ** 2).mean())), 3),
                  "strong_gt_0p15mm": int((np.abs(b) > 0.15).sum())}
    return out
if __name__ == "__main__":
    for p in sys.argv[1:]: print(p.split("/")[-2], json.dumps(roll(p)))
