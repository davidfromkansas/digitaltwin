import sys, json
sys.path.insert(0, "gates"); import rl_eval
r = rl_eval.load(sys.argv[1]); z = set(json.load(open(sys.argv[2])))
jn = [r.getJointName(i) for i in range(r.getJointCount())]
for lod in range(r.getLODCount()):
    used = set()
    for mi in r.getMeshIndicesForLOD(lod):
        for v in range(r.getSkinWeightsCount(mi)):
            used.update(r.getSkinWeightsJointIndices(mi, v))
    un = {jn[i] for i in used}
    print("lod", lod, "skinned joints", len(un), "of the 138 used:", len(un & z), flush=True)
    if lod >= 1: break
