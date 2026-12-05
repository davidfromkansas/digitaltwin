"""Export UV->3D position & normal maps (1024x1024) for David_Head skin (material 0)."""
import bpy, os, numpy as np
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"C:\Users\Administrator\repos\metahuman-twin\export\fbx_v4\David_Head.fbx")
head = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("David_Head")][0]
me = head.data; mw = head.matrix_world; rot = mw.to_3x3()
uv_layer = me.uv_layers[0].data

# Export triangles (v0,v1,v2 world pos, world nrm, uv0,uv1,uv2) for material 0 (Head skin)
me.calc_loop_triangles()
pos_list, nrm_list, uv_list = [], [], []
for tri in me.loop_triangles:
    if tri.material_index != 0:
        continue
    ps, ns, uvs = [], [], []
    for li in tri.loops:
        v = me.vertices[me.loops[li].vertex_index]
        ps.append(tuple(mw @ v.co))
        ns.append(tuple((rot @ v.normal).normalized()))
        u = uv_layer[li].uv
        uvs.append((u.x, u.y))
    pos_list.append(ps); nrm_list.append(ns); uv_list.append(uvs)

out = r"C:\Users\Administrator\repos\metahuman-twin\takes\ref\head_uv_tris.npz"
np.savez(out, pos=np.array(pos_list, np.float32), nrm=np.array(nrm_list, np.float32), uv=np.array(uv_list, np.float32))
print("SAVED TRIS", len(pos_list))
