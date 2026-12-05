import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"C:\Users\Administrator\repos\metahuman-twin\export\fbx\David_Head.fbx")
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
me = o.data
acc = {}
for p in me.polygons:
    n = me.materials[p.material_index].name
    for vi in p.vertices:
        acc.setdefault(n, []).append(o.matrix_world @ me.vertices[vi].co)
for n, vs in acc.items():
    if 'Eye' in n or 'Head' in n:
        c = sum(vs, Vector()) / len(vs)
        xs = [v.x for v in vs]
        print("MAT", n, len(vs), "centroid", tuple(round(a, 4) for a in c), "xrange", round(min(xs), 4), round(max(xs), 4))
arm = [x for x in bpy.data.objects if x.type == 'ARMATURE'][0]
for b in arm.data.bones:
    if 'eye' in b.name.lower() and ('FACIAL_L_Eye' == b.name or 'FACIAL_R_Eye' == b.name or b.name.lower() in ('facial_l_eye', 'facial_r_eye')):
        print("BONE", b.name, tuple(round(a, 4) for a in arm.matrix_world @ b.head_local))
