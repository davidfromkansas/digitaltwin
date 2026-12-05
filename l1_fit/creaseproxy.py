"""Fast proxy for gates/rl_crease.py: put a candidate L1 neutral under an existing rig's pose deltas."""
import sys, numpy as np, tempfile, os
sys.path.insert(0, "gates"); import rl_crease
m = np.load("l1_fit/_dna_map.npz"); H = "head_lod0_mesh"; rig = sys.argv[1]; d = dict(np.load(rig)); N = d[f"neutral__{H}"].astype(float)
for fit in sys.argv[2:]:
    V = np.load(fit)["V"]; Nn = np.empty_like(N); Nn[:, m["perm"]] = V[m["idx"]] / 0.01 * m["sg"]
    e = dict(d)
    for p in ("smile", "jaw_open", "pucker"): e[f"{p}__{H}"] = d[f"{p}__{H}"].astype(float) - N + Nn
    e[f"neutral__{H}"] = Nn; t = os.path.join(tempfile.gettempdir(), "_cp.npz"); np.savez(t, **e); r = rl_crease.crease(t)
    print(os.path.basename(fit), {p: (v["sharp_edges"], v["new_sharp_vs_neutral"], v["p99_deg"], v["upper_lip_side"], v["lower_lip_side"], v["slit"]) for p, v in r.items()})
    if os.environ.get("KEEP"): np.savez(os.environ["KEEP"], **e)
