"""Export the fit54 head mesh with UVs: vertices (world, m), loop triangles (vertex indices), per-corner UV, material index and names."""
import bpy, sys, numpy as np
src, out = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=src)
head = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices)); me = head.data; mw = np.array(head.matrix_world)
V = np.array([v.co[:] for v in me.vertices]); V = V @ mw[:3, :3].T + mw[:3, 3]
me.calc_loop_triangles(); uvl = me.uv_layers[0].data
T = np.array([[me.loops[l].vertex_index for l in t.loops] for t in me.loop_triangles]); UV = np.array([[uvl[l].uv[:] for l in t.loops] for t in me.loop_triangles])
M = np.array([t.material_index for t in me.loop_triangles])
np.savez(out, V=V, T=T, UV=UV, M=M, mats=np.array([m.name if m else "" for m in me.materials]), uvnames=np.array([u.name for u in me.uv_layers]))
print("UVEXPORT", head.name, V.shape, T.shape, [m.name if m else "" for m in me.materials], [u.name for u in me.uv_layers])
