import bpy
from mathutils import Vector
R = r"C:\Users\Administrator\repos\metahuman-twin\export"
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in (r"\fbx\David_Head.fbx", r"\grooms\MH_Groom_Head.fbx", r"\grooms\Hair_S_Messy_cards.fbx", r"\grooms\Eyebrows_M_Natural_cards.fbx"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=R + f)
    for o in set(bpy.data.objects) - before:
        if o.type != 'MESH': continue
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
        print("OBJ", f.split("\\")[-1], o.name, len(vs), "polys", len(o.data.polygons), "uv", [u.name for u in o.data.uv_layers], "min", tuple(round(a,3) for a in mn), "max", tuple(round(a,3) for a in mx), "mats", [m.name for m in o.data.materials][:6], "attrs", [a.name for a in o.data.attributes][:12])
