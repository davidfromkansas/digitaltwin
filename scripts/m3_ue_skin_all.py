"""Host-side: pose each expression in Unreal, read the posed LOD0 skin, and compare it per vertex with the local RigLogic + linear-skinning result.
Vertex correspondence comes from the neutral pose. Usage: mesh_asset out_dir rl_npz"""
import json, subprocess, sys, time, os
import numpy as np
from scipy.spatial import cKDTree
R = "C:/Users/Administrator/repos/metahuman-twin"
mesh, out, rl = sys.argv[1], sys.argv[2], np.load(sys.argv[3]); EXPR = json.load(open(R + "/gates/_expr.json")); H = "__head_lod0_mesh"
def run(s): subprocess.run([sys.executable, R + "/scripts/run_in_editor.py", f"{R}/scripts/{s}"], capture_output=True)
def setargs(**a): json.dump(a, open(R + "/scripts/_ue_pose_args.json", "w"))
def skin(tag):
    f = f"{out}/skin_{tag}.json"
    setargs(mesh=mesh, tag=tag, controls=EXPR[tag], actor_yaw=180); run("m3_ue_pose.py"); time.sleep(5)
    setargs(skin=f); run("m3_ue_skin.py"); return np.array(json.load(open(f)))
loc = lambda t: rl[t + H][:, [0, 2, 1]].astype(float)
U0 = skin("neutral"); d0, idx = cKDTree(U0).query(loc("neutral")); res = {"neutral_match_max_mm": round(float(d0.max() * 10), 4), "verts": int(len(idx))}
for tag in EXPR:
    for attempt in range(4):
        U = skin(tag)[idx]; M = loc(tag); e = np.linalg.norm(U - M, axis=1) * 10; mv = np.linalg.norm(M - loc("neutral"), axis=1) * 10
        ue_mv = np.linalg.norm(U - U0[idx], axis=1) * 10
        if tag == "neutral" or (ue_mv.max() > 0.5 * mv.max() and e.max() < 0.5 * mv.max()): break
    res[tag] = dict(attempts=attempt + 1, local_move_max_mm=round(float(mv.max()), 2), ue_move_max_mm=round(float(ue_mv.max()), 2), diff_p50_mm=round(float(np.percentile(e, 50)), 3),
                    diff_p95_mm=round(float(np.percentile(e, 95)), 3), diff_p99_mm=round(float(np.percentile(e, 99)), 3), diff_max_mm=round(float(e.max()), 3), n_gt_0p5mm=int((e > 0.5).sum()))
    np.save(f"{out}/skin_err_{tag}.npy", e.astype(np.float32)); print(tag, res[tag], flush=True)
json.dump(res, open(os.path.dirname(out.rstrip("/")) + "/ue_skin_compare.json", "w"), indent=1); print(res["neutral_match_max_mm"])
