"""Smile correction for the upper lip, written into the DNA so Unreal and RigLogic both use it.
The MetaHuman smile barely moves the centre of the upper lip; on a forward-set upper lip the skin between the lip line and the
nose then rolls into a ridge + groove. This relaxes that band in the smiling pose (inferred: no smiling scan exists) and
stores the result as extra deltas on the mouth_cornerPull_left / _right blendshape targets (LOD0 head).
The same relaxation can be applied to another pose (e.g. jaw_open, stored on the jaw_open target).
usage (WSL): rl_smilefix.py <in.dna> <out.dna> [iters] [strength] [pose] [target[,target_right]]"""
import sys, json, numpy as np
sys.path.insert(0, "gates"); import rl_eval
from rl_eval import dna
src, dst = sys.argv[1], sys.argv[2]; IT = int(sys.argv[3]) if len(sys.argv) > 3 else 30; K = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
POSE = sys.argv[5] if len(sys.argv) > 5 else "smile"; TG = sys.argv[6].split(",") if len(sys.argv) > 6 else ["mouth_cornerPull_left", "mouth_cornerPull_right"]
rig = rl_eval.Rig(src); r = rig.r; H = "head_lod0_mesh"; mi = [r.getMeshName(i) for i in range(r.getMeshCount())].index(H); m = rig.meshes[H]; N = m["P"]; n = len(N); F = m["F"]
for i in range(len(rig.ctl)): rig.ri.setRawControl(i, 0.0)
for k, v in rl_eval.EXPR[POSE].items(): rig.ri.setRawControl(rig.ctl.index(k), float(v))
rig.rl.calculate(rig.ri); out = np.array(rig.ri.getJointOutputs(), float).reshape(rig.nj, 9); M = rig.world(out) @ np.linalg.inv(rig.W0); bw = np.array(rig.ri.getBlendShapeOutputs(), float)
P = N.copy()
for ch, vi, d in m["bs"]:
    if bw[ch] != 0: P[vi] += bw[ch] * d
A = np.zeros((n, 3, 3)); T = np.zeros((n, 3))
for v in range(n):
    for j, w in zip(m["ji"][v], m["jw"][v]): A[v] += w * M[j, :3, :3]; T[v] += w * M[j, :3, 3]
S = np.einsum("vij,vj->vi", A, P) + T  # smiling pose
top = np.array([rig.jn[j[int(np.argmax(w))]] for j, w in zip(m["ji"], m["jw"])]); up, fwd = 1, 2
lip = np.array(["Lip" in t for t in top]); c = N[lip].mean(0); rr = N - c
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lab = np.array([any(k in t for k in ("LipUpper", "LipCorner", "Nasolabial", "NoseL", "Cheek")) for t in top])
wt = lab * ss(rr[:, up], 0.05, 0.35) * (1 - ss(rr[:, up], 1.5, 2.1)) * (1 - ss(np.abs(rr[:, 0]), 3.4, 4.4)) * (rr[:, fwd] > -1.2) * K
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
deg = np.zeros(n); np.add.at(deg, E[:, 0], 1); np.add.at(deg, E[:, 1], 1); deg = np.maximum(deg, 1)
def navg(X):
    Y = np.zeros_like(X); np.add.at(Y, E[:, 0], X[E[:, 1]]); np.add.at(Y, E[:, 1], X[E[:, 0]]); return Y / deg[:, None]
Q = S.copy()
for _ in range(IT): Q = Q + wt[:, None] * (navg(Q) - Q)
dp = Q - S; dr = np.einsum("vij,vj->vi", np.linalg.inv(A), dp); mv = np.linalg.norm(dp, axis=1) * 10
# split between the two corner-pull targets by side (each is at 1.0 in a full smile)
ti = [[t for t, (ch, vi, d) in enumerate(m["bs"]) if rig.bsn[ch] == g][0] for g in TG]; tl = ti[0]
if len(ti) == 2:
    sl = np.sign(N[m["bs"][tl][1], 0].mean() - c[0]); wl = np.clip(0.5 + sl * rr[:, 0] / 1.0, 0, 1); shares = ((ti[0], wl), (ti[1], 1 - wl))
else: shares = ((tl, np.ones(n)),)
stream = dna.FileStream(dst, dna.FileStream.AccessMode_Write, dna.FileStream.OpenMode_Binary); w = dna.BinaryStreamWriter(stream); w.setFrom(r)
for t, share in shares:
    ch, vi, d = m["bs"][t]; full = np.zeros((n, 3)); full[vi] = d; full += share[:, None] * dr; idx = np.where(np.abs(full).max(1) > 1e-6)[0]
    w.setBlendShapeTargetVertexIndices(mi, t, idx.tolist()); w.setBlendShapeTargetDeltas(mi, t, full[idx].tolist())
w.write()
if not dna.Status.isOk(): raise RuntimeError("DNA write failed")
print("SMILEFIX", json.dumps(dict(iters=IT, strength=K, verts=int((wt > 0).sum()), moved_p50_p95_max_mm=np.round(np.percentile(mv[wt > 0], [50, 95, 100]), 2).tolist(), pose=POSE, targets=TG)))
