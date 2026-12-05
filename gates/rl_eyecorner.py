"""Neutral-shape edit of the eye-corner region, written into the DNA (rig, joints, skin weights and blendshape deltas untouched).
usage (WSL): rl_eyecorner.py dump <in.dna> <out.npz>            neutral positions + triangles of every LOD mesh
             rl_eyecorner.py apply <in.dna> <edited.npz> <out.dna>   write back the positions in edited.npz (key P_<mesh>)"""
import os, sys, numpy as np
B = "/opt/OpenRigLogic/build"; sys.path[:0] = [B + "/python/dna", B + "/python/riglogic"]
import dna
def load(path):
    s = dna.FileStream(path, dna.FileStream.AccessMode_Read, dna.FileStream.OpenMode_Binary); r = dna.BinaryStreamReader(s, dna.DataLayer_All); r.read()
    if not dna.Status.isOk(): raise RuntimeError("DNA load failed")
    return r
r = load(sys.argv[2]); names = [r.getMeshName(i) for i in range(r.getMeshCount())]
if sys.argv[1] == "dump":
    o = {}
    for m, nm in enumerate(names):
        o["P_" + nm] = np.stack([r.getVertexPositionXs(m), r.getVertexPositionYs(m), r.getVertexPositionZs(m)], 1).astype(np.float32)
        if "lod0" in nm:
            lp = list(r.getVertexLayoutPositionIndices(m)); F = []
            for f in range(r.getFaceCount(m)):
                l = [lp[k] for k in r.getFaceVertexLayoutIndices(m, f)]; F += [[l[0], l[i], l[i + 1]] for i in range(1, len(l) - 1)]
            o["F_" + nm] = np.array(F, np.int32)
    jn = [r.getJointName(i) for i in range(r.getJointCount())]
    o["joints"] = np.array(jn); np.savez_compressed(sys.argv[3], **o); print({k: v.shape for k, v in o.items() if k.startswith("P_")})
else:
    e = np.load(sys.argv[3]); st = dna.FileStream(sys.argv[4], dna.FileStream.AccessMode_Write, dna.FileStream.OpenMode_Binary); w = dna.BinaryStreamWriter(st); w.setFrom(r)
    for m, nm in enumerate(names):
        if "P_" + nm in e.files:
            P = e["P_" + nm]; assert len(P) == r.getVertexPositionCount(m); w.setVertexPositions(m, P.astype(float).tolist())
            P0 = np.stack([r.getVertexPositionXs(m), r.getVertexPositionYs(m), r.getVertexPositionZs(m)], 1).astype(float); mv = np.linalg.norm(P - P0, axis=1) > 0.003      # the DNA stores vertex normals; left alone they light the moved lids as if still in the old shape (a false ridge above the lid margin)
            if mv.any() and r.getFaceCount(m):
                lp = np.array(r.getVertexLayoutPositionIndices(m)); ln = np.array(r.getVertexLayoutNormalIndices(m)); F = []
                for f_ in range(r.getFaceCount(m)):
                    l = [lp[k] for k in r.getFaceVertexLayoutIndices(m, f_)]; F += [[l[0], l[i], l[i + 1]] for i in range(1, len(l) - 1)]
                F = np.array(F)
                def sn(X):
                    fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); N = np.zeros_like(X)
                    for i in range(3): np.add.at(N, F[:, i], fn)
                    return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
                dN = sn(P.astype(float)) - sn(P0); N = np.stack([r.getVertexNormalXs(m), r.getVertexNormalYs(m), r.getVertexNormalZs(m)], 1).astype(float)
                sel = mv[lp]; N[ln[sel]] += dN[lp[sel]]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; w.setVertexNormals(m, N.tolist()); print(nm, "normals updated", int(len(np.unique(ln[sel]))))
    bs = float(os.environ.get("BLINK_SCALE", 1))      # the edited neutral starts part-closed, so the blink's joint travel is scaled down to end where the lids meet (combination correctives are not rescaled)
    if bs != 1:
        rc = [r.getRawControlName(i) for i in range(r.getRawControlCount())]; bi = {rc.index("CTRL_expressions.eyeBlinkL"), rc.index("CTRL_expressions.eyeBlinkR")}; n = 0
        for g in range(r.getJointGroupCount()):
            ii = list(r.getJointGroupInputIndices(g)); oo = r.getJointGroupOutputIndices(g); v = np.array(r.getJointGroupValues(g), np.float32).reshape(len(oo), len(ii))
            for c, i in enumerate(ii):
                if i in bi: v[:, c] *= bs; n += int((v[:, c] != 0).sum())
            w.setJointGroupValues(g, v.ravel().tolist())
        print("blink joint deltas scaled", bs, n)
    w.write()
    if not dna.Status.isOk(): raise RuntimeError("DNA write failed")
    print("written", sys.argv[4])
