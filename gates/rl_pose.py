"""Pose the DNA rig with RigLogic (joints + skin weights + blendshapes) and dump the posed vertices of every lod0 mesh.
usage (WSL): rl_pose.py <in.dna> <out.npz> ctrl=value ...   (ctrl = substring-free raw control name, e.g. CTRL_expressions.eyeBlinkL=0.3;  'list' prints control names)"""
import sys, numpy as np
B = "/opt/OpenRigLogic/build"; sys.path[:0] = [B + "/python/dna", B + "/python/riglogic"]
import dna, riglogic as rlm
s = dna.FileStream(sys.argv[1], dna.FileStream.AccessMode_Read, dna.FileStream.OpenMode_Binary); r = dna.BinaryStreamReader(s, dna.DataLayer_All); r.read()
rc = [r.getRawControlName(i) for i in range(r.getRawControlCount())]
if sys.argv[2] == "list": print("\n".join(rc)); print([a for a in dir(rlm.RigInstance) if not a.startswith("_")]); print(r.getRotationUnit(), r.getTranslationUnit()); sys.exit()
rl = rlm.RigLogic.create(r); inst = rlm.RigInstance.create(rl)
for a in sys.argv[3:]:
    k, v = a.split("="); inst.setRawControl(rc.index(k), float(v))
rl.calculate(inst)
J = r.getJointCount(); jo = np.array(inst.getJointOutputs(), float); assert len(jo) == 9 * J, (len(jo), J); jo = jo.reshape(J, 9)
par = [r.getJointParentIndex(j) for j in range(J)]
T0 = np.stack([r.getNeutralJointTranslationXs(), r.getNeutralJointTranslationYs(), r.getNeutralJointTranslationZs()], 1).astype(float)
R0 = np.stack([r.getNeutralJointRotationXs(), r.getNeutralJointRotationYs(), r.getNeutralJointRotationZs()], 1).astype(float)
def rot(e):
    x, y, z = np.radians(e); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def world(T, R, S):
    W = [None] * J
    for j in range(J):
        M = np.eye(4); M[:3, :3] = rot(R[j]) * S[j][None]; M[:3, 3] = T[j]
        W[j] = M if par[j] == j else W[par[j]] @ M
    return np.array(W)
W0 = world(T0, R0, np.ones((J, 3))); W1 = world(T0 + jo[:, :3], R0 + jo[:, 3:6], 1 + jo[:, 6:9]); SK = W1 @ np.linalg.inv(W0)
bo = np.array(inst.getBlendShapeOutputs(), float); o = {"moved_joints": np.array([r.getJointName(int(j)) for j in np.where(np.abs(jo).max(1) > 1e-6)[0]])}
for m in range(r.getMeshCount()):
    nm = r.getMeshName(m)
    if "eye" in nm and "Left" in nm or "eyeRight" in nm: continue      # globes stay put
    P = np.stack([r.getVertexPositionXs(m), r.getVertexPositionYs(m), r.getVertexPositionZs(m)], 1).astype(float)
    for t in range(r.getBlendShapeTargetCount(m)):
        w = bo[r.getBlendShapeChannelIndex(m, t)]
        if abs(w) > 1e-6:
            vi = np.array(r.getBlendShapeTargetVertexIndices(m, t)); P[vi] += w * np.stack([r.getBlendShapeTargetDeltaXs(m, t), r.getBlendShapeTargetDeltaYs(m, t), r.getBlendShapeTargetDeltaZs(m, t)], 1)
    Q = np.zeros_like(P); Ph = np.c_[P, np.ones(len(P))]
    for v in range(len(P)):
        for w, j in zip(r.getSkinWeightsValues(m, v), r.getSkinWeightsJointIndices(m, v)): Q[v] += w * (SK[j] @ Ph[v])[:3]
    o["P_" + nm] = Q.astype(np.float32)
np.savez_compressed(sys.argv[2], **o); print("posed", len(o) - 1, "meshes; joints moved", len(o["moved_joints"]), "bs active", int((np.abs(bo) > 1e-6).sum()))
