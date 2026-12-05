"""Evaluate the MetaHuman face rig the way Unreal does (Epic's OpenRigLogic) straight from a .dna file:
set expression controls -> joint outputs + blendshape weights -> linear-blend-skinned LOD0 meshes. Runs under WSL
(bindings built in /opt/OpenRigLogic/build). usage: rl_eval.py <head.dna> <out.npz> [--list]"""
import sys, json, numpy as np
B = "/opt/OpenRigLogic/build"; sys.path[:0] = [B + "/python/dna", B + "/python/riglogic"]
import dna, riglogic

def load(path):
    s = dna.FileStream(path, dna.FileStream.AccessMode_Read, dna.FileStream.OpenMode_Binary)
    r = dna.BinaryStreamReader(s, dna.DataLayer_All); r.read()
    if not dna.Status.isOk(): raise RuntimeError("DNA load failed")
    return r

def euler(rx, ry, rz):  # degrees, Maya xyz order: R = Rz @ Ry @ Rx
    x, y, z = np.radians([rx, ry, rz]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])

class Rig:
    def __init__(s, path):
        r = s.r = load(path); s.nj = r.getJointCount(); s.jn = [r.getJointName(i) for i in range(s.nj)]
        s.par = [r.getJointParentIndex(i) for i in range(s.nj)]
        s.t0 = np.stack([r.getNeutralJointTranslationXs(), r.getNeutralJointTranslationYs(), r.getNeutralJointTranslationZs()], 1).astype(float)
        s.r0 = np.stack([r.getNeutralJointRotationXs(), r.getNeutralJointRotationYs(), r.getNeutralJointRotationZs()], 1).astype(float)
        s.rl = riglogic.RigLogic(r); s.ri = riglogic.RigInstance(s.rl); s.ri.setLOD(0)
        s.ctl = [r.getRawControlName(i) for i in range(r.getRawControlCount())]; s.bsn = [r.getBlendShapeChannelName(i) for i in range(r.getBlendShapeChannelCount())]
        s.W0 = s.world(np.zeros((s.nj, 9))); s.meshes = {}
        for m in range(r.getMeshCount()):
            nm = r.getMeshName(m)
            if "lod0" not in nm: continue
            P = np.stack([r.getVertexPositionXs(m), r.getVertexPositionYs(m), r.getVertexPositionZs(m)], 1).astype(float); n = len(P)
            ji, jw = [], []
            for v in range(n): ji.append(list(r.getSkinWeightsJointIndices(m, v))); jw.append(list(r.getSkinWeightsValues(m, v)))
            bs = []
            for t in range(r.getBlendShapeTargetCount(m)):
                vi = np.array(r.getBlendShapeTargetVertexIndices(m, t), int)
                d = np.stack([r.getBlendShapeTargetDeltaXs(m, t), r.getBlendShapeTargetDeltaYs(m, t), r.getBlendShapeTargetDeltaZs(m, t)], 1).astype(float)
                bs.append((r.getBlendShapeChannelIndex(m, t), vi, d))
            F = []
            lp = list(r.getVertexLayoutPositionIndices(m))
            for f in range(r.getFaceCount(m)):
                l = [lp[k] for k in r.getFaceVertexLayoutIndices(m, f)]
                F += [[l[0], l[i], l[i + 1]] for i in range(1, len(l) - 1)]
            s.meshes[nm] = dict(P=P, ji=ji, jw=jw, bs=bs, F=np.array(F, int))

    def world(s, out):
        W = [None] * s.nj
        # delta rotation composed onto the neutral rotation, as Unreal does (verified against Unreal bone positions: 0.00 mm); adding Euler angles is off by up to 1.6 mm
        for j in range(s.nj):  # DNA joints are ordered parents-first
            L = np.eye(4); L[:3, :3] = euler(*s.r0[j]) @ euler(*out[j, 3:6]) @ np.diag(1 + out[j, 6:9]); L[:3, 3] = s.t0[j] + out[j, :3]
            W[j] = L if s.par[j] == j else W[s.par[j]] @ L
        return np.stack(W)

    def pose(s, controls):
        for i in range(len(s.ctl)): s.ri.setRawControl(i, 0.0)
        miss = [k for k in controls if k not in s.ctl]
        for k, v in controls.items():
            if k in s.ctl: s.ri.setRawControl(s.ctl.index(k), float(v))
        s.rl.calculate(s.ri); jo = np.array(s.ri.getJointOutputs(), float)
        per = len(jo) // s.nj; assert per == 9 and len(jo) == s.nj * 9, f"unexpected joint output layout: {len(jo)} for {s.nj} joints"
        out = jo.reshape(s.nj, 9); W = s.world(out); M = W @ np.linalg.inv(s.W0); bw = np.array(s.ri.getBlendShapeOutputs(), float); res = {}
        for nm, m in s.meshes.items():
            P = m["P"].copy()
            for ch, vi, d in m["bs"]:
                if bw[ch] != 0: P[vi] += bw[ch] * d
            Q = np.zeros_like(P)
            for v in range(len(P)):
                for j, w in zip(m["ji"][v], m["jw"][v]): Q[v] += w * (M[j, :3, :3] @ P[v] + M[j, :3, 3])
            res[nm] = Q
        return res, dict(missing_controls=miss, joints_moved=int((np.abs(out).max(1) > 1e-6).sum()), blendshapes_active=int((np.abs(bw) > 1e-4).sum()), blendshape_weights={s.bsn[i]: round(float(bw[i]), 4) for i in np.nonzero(np.abs(bw) > 1e-4)[0]}, joint_pos=W[:, :3, 3])

EXPR = {
    "neutral": {},
    "blink": {"CTRL_expressions.eyeBlinkL": 1, "CTRL_expressions.eyeBlinkR": 1},
    "jaw_open": {"CTRL_expressions.jawOpen": 1},
    "smile": {"CTRL_expressions.mouthCornerPullL": 1, "CTRL_expressions.mouthCornerPullR": 1, "CTRL_expressions.eyeCheekRaiseL": 0.5, "CTRL_expressions.eyeCheekRaiseR": 0.5},
    "brows_up": {"CTRL_expressions.browRaiseInL": 1, "CTRL_expressions.browRaiseInR": 1, "CTRL_expressions.browRaiseOuterL": 1, "CTRL_expressions.browRaiseOuterR": 1},
    "look_left": {"CTRL_expressions.eyeLookLeftL": 1, "CTRL_expressions.eyeLookLeftR": 1},
    "pucker": {"CTRL_expressions.mouthLipsPurseUL": 1, "CTRL_expressions.mouthLipsPurseUR": 1, "CTRL_expressions.mouthLipsPurseDL": 1, "CTRL_expressions.mouthLipsPurseDR": 1,
               "CTRL_expressions.mouthFunnelUL": 1, "CTRL_expressions.mouthFunnelUR": 1, "CTRL_expressions.mouthFunnelDL": 1, "CTRL_expressions.mouthFunnelDR": 1},
    "smile_left": {"CTRL_expressions.mouthCornerPullL": 1, "CTRL_expressions.eyeCheekRaiseL": 0.5},
    "smile_jaw": {"CTRL_expressions.mouthCornerPullL": 1, "CTRL_expressions.mouthCornerPullR": 1, "CTRL_expressions.eyeCheekRaiseL": 0.5, "CTRL_expressions.eyeCheekRaiseR": 0.5,
                  "CTRL_expressions.jawOpen": 1},
}
if __name__ == "__main__":
    rig = Rig(sys.argv[1])
    if "--list" in sys.argv:
        print(json.dumps(dict(joints=rig.nj, controls=len(rig.ctl), blendshape_channels=len(rig.bsn), meshes={k: len(v["P"]) for k, v in rig.meshes.items()},
                              sample=[c for c in rig.ctl if any(t in c for t in ("jawOpen", "eyeBlink", "mouthCornerPull", "browRaise", "eyeLook", "Purse", "Funnel"))][:40])))
        sys.exit()
    save, info = dict(joint_names=np.array(rig.jn)), {}
    for tag, c in EXPR.items():
        res, st = rig.pose(c); save[f"J__{tag}"] = st.pop("joint_pos"); info[tag] = st
        for nm, Q in res.items(): save[f"{tag}__{nm}"] = Q.astype(np.float32)
    for nm, m in rig.meshes.items(): save[f"F__{nm}"] = m["F"]; save[f"P0__{nm}"] = m["P"].astype(np.float32)
    hm = rig.meshes["head_lod0_mesh"]; save["head_top_joint"] = np.array([rig.jn[j[int(np.argmax(w))]] for j, w in zip(hm["ji"], hm["jw"])])
    save["info_json"] = np.array(json.dumps(info)); np.savez_compressed(sys.argv[2], **save); print("RLEVAL", json.dumps(info))
