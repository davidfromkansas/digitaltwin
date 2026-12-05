"""Host-side driver: pose the exported Unreal face mesh through Unreal's RigLogic for each expression, confirm the pose
took (bone positions vs the local RigLogic evaluation), then screenshot it. Usage: mesh_asset out_dir rl_npz [tags]"""
import json, subprocess, sys, time, os
import numpy as np
R = "C:/Users/Administrator/repos/metahuman-twin"
mesh, out, rl = sys.argv[1], sys.argv[2], np.load(sys.argv[3]); os.makedirs(out, exist_ok=True)
EXPR = json.load(open(R + "/gates/_expr.json")); tags = sys.argv[4].split(",") if len(sys.argv) > 4 else list(EXPR)
jn = [str(x) for x in rl["joint_names"]]
D = 140  # camera distance cm, narrow lens
V = {"front": ([0, -D, 160], 90, 12), "three_quarter": ([-D * .7, -D * .7, 160], 45, 12), "mfront": ([0, -D, 153.5], 90, 5), "mprofile": ([-D, -9, 153.5], 0, 5)}
def run(s): subprocess.run([sys.executable, R + "/scripts/run_in_editor.py", f"{R}/scripts/{s}"], capture_output=True)
def setargs(**a): json.dump(a, open(R + "/scripts/_ue_pose_args.json", "w"))
def bonediff(tag):
    b = json.load(open(f"{out}/bones_{tag}.json")); com = [j for j in jn if j in b and max(map(abs, b[j])) > 1e-6]
    U = np.array([b[j] for j in com]); M = rl["J__" + tag][[jn.index(j) for j in com]][:, [0, 2, 1]]
    return float(np.linalg.norm(U - M, axis=1).max() * 10)
for tag in tags:
    ok = False
    for attempt in range(6):
        setargs(mesh=mesh, tag=tag, controls=EXPR[tag], actor_yaw=180); run("m3_ue_pose.py"); time.sleep(5)
        setargs(bones=f"{out}/bones_{tag}.json"); run("m3_ue_shot.py"); d = bonediff(tag)
        if d < 2.5: ok = True; break
    for v, (cam, yaw, fov) in V.items():
        f = f"{out}/ue_{v}_{tag}.png"
        if os.path.exists(f): os.remove(f)
        setargs(cam=cam, yaw=yaw, fov=fov, out=f); run("m3_ue_shot.py")
        for _ in range(40):
            if os.path.exists(f): break
            time.sleep(1)
        time.sleep(2)
    setargs(bones=f"{out}/bones_after_{tag}.json"); run("m3_ue_shot.py")
    print(tag, "pose_ok", ok, "attempts", attempt + 1, "joint_diff_max_mm %.2f" % d, flush=True)
