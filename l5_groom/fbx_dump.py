"""Blender: dump an FBX's meshes (world-space vertices in metres as Blender imports them, triangles, per-corner UVs) to an npz. usage: blender -b --python l5_groom/fbx_dump.py -- in.fbx out.npz"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=a[0]); o = {}
for ob in bpy.data.objects:
    if ob.type != "MESH": continue
    me = ob.data; me.calc_loop_triangles(); V = np.array([ob.matrix_world @ v.co for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles]); L = np.array([t.loops[:] for t in me.loop_triangles])
    uv = np.array([d.uv[:] for d in me.uv_layers[0].data]) if me.uv_layers else np.zeros((len(me.loops), 2)); n = ob.name.replace(".", "_")
    o[n + "_V"] = V; o[n + "_T"] = T; o[n + "_UV"] = uv[L]; o[n + "_M"] = np.array([me.polygons[t.polygon_index].material_index for t in me.loop_triangles]); print("MESH", ob.name, V.shape, T.shape, [m.name for m in me.materials], V.min(0), V.max(0))
np.savez(a[1], **o)
