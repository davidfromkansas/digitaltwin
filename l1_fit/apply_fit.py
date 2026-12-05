"""Blender: apply l1_fit/fit.npz to the base head FBX (all shape keys shifted by the same delta), export FBX."""
import bpy, sys, numpy as np
fbx, fit, out = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]
d = np.load(fit); n = len(d["V"])
Minv = np.array(head.matrix_world.inverted().to_3x3())
delta = ((d["V"] - d["V0"]) @ Minv.T).astype(np.float32)
me = head.data; assert len(me.vertices) == n
buf = np.empty(n * 3, np.float32)
if me.shape_keys:
    for kb in me.shape_keys.key_blocks:
        kb.data.foreach_get("co", buf); kb.data.foreach_set("co", (buf.reshape(-1, 3) + delta).ravel())
me.vertices.foreach_get("co", buf); me.vertices.foreach_set("co", (buf.reshape(-1, 3) + delta).ravel()); me.update()
print("APPLIED keys", len(me.shape_keys.key_blocks) if me.shape_keys else 0, "max delta local", float(np.abs(delta).max()))
bpy.ops.export_scene.fbx(filepath=out, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE')
