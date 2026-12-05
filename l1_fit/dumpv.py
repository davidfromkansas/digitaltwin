import bpy, sys, numpy as np
fbx, out = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
h = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]; n = len(h.data.vertices)
b = np.empty(n * 3, np.float32); h.data.vertices.foreach_get("co", b); M = np.array(h.matrix_world)
np.save(out, b.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); print("DUMPV", n)
