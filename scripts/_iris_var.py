"""Shoot iris variants (pattern mask + shading) for a side-by-side -> export/take6_groom/_irisvar.jpg"""
import json, os, subprocess, sys, time, copy, cv2, numpy as np
R = "C:/Users/Administrator/repos/metahuman-twin"; G = f"{R}/export/take6_groom"; B = json.load(open(f"{R}/scripts/eye_params.json")); T = "/MetaHumanCharacter/Lookdev_UHM/Eye/Textures/Iris/"
V = {"A": ("T_Iris_A_M", "T_Iris_A_N"), "C": ("T_Iris_C_M", "T_iris_C_N"), "E": ("T_Iris_E_M", "T_iris_E_N"), "G": ("T_Iris_G_M", "T_iris_G_N")}; ims = []
for k, (m, n) in V.items():
    p = copy.deepcopy(B); p["eye"]["tex"] = {"Iris Pattern Masks": T + m, "Iris Normal": T + n}; p["eye"]["scalar"].update({"Iris Color Value Variation": 0.45, "Iris Normal Strength": 2.5})
    json.dump(p, open(f"{R}/scripts/eye_params.json", "w")); out = f"{G}/iv_{k}.png"
    subprocess.run([sys.executable, "scripts/run_in_editor.py", f"{R}/scripts/groom_ue_eyes.py"], cwd=R, capture_output=True)
    json.dump({"cam": [-3.2, 60, 160.6], "yaw": -90, "fov": 3.2, "out": out}, open(f"{R}/scripts/_ue_pose_args.json", "w"))
    for rep in range(2):
        if os.path.exists(out): os.remove(out)
        subprocess.run([sys.executable, "scripts/run_in_editor.py", f"{R}/scripts/groom_ue_scene.py"], cwd=R, capture_output=True)
        for i in range(40):
            if os.path.exists(out) and os.path.getsize(out) > 0: break
            time.sleep(1)
        time.sleep(2)
    ims.append(cv2.imread(out)[150:550, 250:800, :3])
json.dump(B, open(f"{R}/scripts/eye_params.json", "w")); cv2.imwrite(f"{G}/_irisvar.jpg", np.vstack([np.hstack(ims[:2]), np.hstack(ims[2:])]))
