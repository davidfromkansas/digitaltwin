import sys, numpy as np
paths = sys.argv[1:]; sys.argv = ["x"]; sys.path.insert(0, "gates")
import rl_eval as R
names = ["FACIAL_R_12IPV_NeckA2", "FACIAL_C_12IPV_NeckB1", "FACIAL_R_12IPV_UnderChin6", "FACIAL_L_12IPV_UnderChin6", "FACIAL_R_12IPV_NeckB4", "FACIAL_L_12IPV_NeckB6", "FACIAL_L_NeckA1", "FACIAL_C_AdamsApple", "FACIAL_C_Jaw", "FACIAL_C_12IPV_Chin3", "FACIAL_L_LipCorner"]
for p in paths:
    r = R.Rig(p)
    for i in range(len(r.ctl)): r.ri.setRawControl(i, 0.0)
    r.ri.setRawControl(r.ctl.index("CTRL_expressions.jawOpen"), 1.0); r.rl.calculate(r.ri)
    o = np.array(r.ri.getJointOutputs(), float).reshape(r.nj, 9); W = r.world(o); mv = np.linalg.norm(W[:, :3, 3] - r.W0[:, :3, 3], axis=1) * 10
    neck = [i for i, n in enumerate(r.jn) if "Neck" in n or "UnderChin" in n or "Adams" in n]
    print(p.split("/")[-1], "db", r.r.getDBName() if hasattr(r.r, "getDBName") else "", "neck-joint move mm p50/p95/max", np.round(np.percentile(mv[neck], [50, 95, 100]), 1), {n.replace("FACIAL_", "").replace("12IPV_", ""): round(float(mv[r.jn.index(n)]), 1) for n in names})
