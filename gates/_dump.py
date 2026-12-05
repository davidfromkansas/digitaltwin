import bpy, sys, numpy as np
out = sys.argv[-1]; res = {}
for p in sys.argv[sys.argv.index("--") + 1:-1]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p)
    V = []
    for o in bpy.data.objects:
        if o.type == "MESH":
            co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); M = np.array(o.matrix_world)
            V.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    res[p.replace("\\", "/").split("/")[-1][:-4]] = np.concatenate(V).astype(np.float32)
np.savez(out, **res)
