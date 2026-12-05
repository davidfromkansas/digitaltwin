import bpy, glob, os
from mathutils import Vector
for f in sorted(glob.glob(r"C:\Users\Administrator\repos\metahuman-twin\export\diag\*.fbx")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    out = []
    for o in [x for x in bpy.data.objects if x.type == 'MESH']:
        me = o.data; acc = {}
        for p in me.polygons:
            n = me.materials[p.material_index].name if me.materials else "none"
            for vi in p.vertices: acc.setdefault(n, []).append(o.matrix_world @ me.vertices[vi].co)
        for n, vs in acc.items():
            c = sum(vs, Vector()) / len(vs)
            out.append(f"{o.name}/{n}:{len(vs)} c=({c.x:.4f},{c.y:.4f},{c.z:.4f})")
    print("DIAG", os.path.basename(f), " | ".join(out))
