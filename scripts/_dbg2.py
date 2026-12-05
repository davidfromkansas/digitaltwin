import json, subprocess, sys, time
R = "C:/Users/Administrator/repos/metahuman-twin"; E = json.load(open(R + "/gates/_expr.json"))
def run(s): return subprocess.run([sys.executable, R + "/scripts/run_in_editor.py", f"{R}/scripts/{s}"], capture_output=True, text=True, errors="ignore").stdout
for tag in ["neutral", "smile", "pucker"]:
    json.dump(dict(mesh="/Game/Twin6L2/Export_fit54s/David6_fit54s_Head", tag=tag, controls=E[tag], actor_yaw=180), open(R + "/scripts/_ue_pose_args.json", "w"))
    o = run("m3_ue_pose.py"); print(tag, [l[:150] for l in o.splitlines() if l.strip()][:4])
    for i in range(4):
        time.sleep(3); o = run("_probe.py"); print([l[225:330] for l in o.splitlines() if "PROBE" in l][:1], flush=True)
