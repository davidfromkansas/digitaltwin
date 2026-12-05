"""Sharp-crease count on the visible skin around the mouth for each RigLogic pose (rig vs auto-fit reference rig)."""
import sys, json, numpy as np
H = "head_lod0_mesh"
def crease(path, poses=("neutral", "smile", "jaw_open", "pucker"), deg=35.0):
    d = np.load(path); N = d[f"neutral__{H}"].astype(float); F = d[f"F__{H}"]; top = d["head_top_joint"]
    ext = N.max(0) - N.min(0); up = int(np.argmax([ext[1], ext[2]])) + 1; fwd = 3 - up
    lip = np.array(["Lip" in t for t in top]); c = N[lip].mean(0); s = np.sign(N[lip, fwd].mean() - N[:, fwd].mean())
    # visible skin near the mouth: within 4.5 cm of the lip centre, in front of the lip-corner depth minus 1.5 cm
    reg = (np.linalg.norm((N - c)[:, [0, up]], axis=1) < 4.5) & (s * (N[:, fwd] - c[fwd]) > -1.5)
    fm = reg[F].all(1); Fr = F[fm]
    e = np.sort(np.concatenate([Fr[:, [0, 1]], Fr[:, [1, 2]], Fr[:, [2, 0]]]), 1); fi = np.tile(np.arange(len(Fr)), 3)
    o = np.lexsort((e[:, 1], e[:, 0])); e, fi = e[o], fi[o]; same = (e[1:] == e[:-1]).all(1)
    ea, fa, fb = e[:-1][same], fi[:-1][same], fi[1:][same]
    def ang(P):
        n = np.cross(P[Fr[:, 1]] - P[Fr[:, 0]], P[Fr[:, 2]] - P[Fr[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        return np.degrees(np.arccos(np.clip((n[fa] * n[fb]).sum(1), -1, 1)))
    a0 = ang(N); out = {}
    for p in poses:
        P = d[f"{p}__{H}"].astype(float); a = ang(P); m = a > deg; mid = N[ea].mean(1)[m] - c
        out[p] = {"sharp_edges": int(m.sum()), "new_sharp_vs_neutral": int((m & (a0 <= deg)).sum()), "p99_deg": round(float(np.percentile(a, 99)), 1),
                  "upper_lip_side": int((mid[:, up] > 0.3).sum()), "lower_lip_side": int((mid[:, up] < -0.3).sum()), "slit": int((np.abs(mid[:, up]) <= 0.3).sum()),
                  "left_right": [int((mid[:, 0] > 0).sum()), int((mid[:, 0] < 0).sum())]}
    return out
if __name__ == "__main__":
    print(json.dumps({p: crease(p) for p in sys.argv[1:]}, indent=0))
