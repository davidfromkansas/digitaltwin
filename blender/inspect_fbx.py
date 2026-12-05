import bpy, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"C:\Users\Administrator\repos\metahuman-twin\export\fbx\David_Head.fbx")
for o in bpy.data.objects:
    if o.type == 'MESH':
        me = o.data
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [round(min(v[i] for v in bb),3) for i in range(3)]; mx = [round(max(v[i] for v in bb),3) for i in range(3)]
        print("MESH", o.name, len(me.vertices), "keys", len(me.shape_keys.key_blocks) if me.shape_keys else 0, "mats", [m.name for m in me.materials][:12], "min", mn, "max", mx)
    elif o.type == 'ARMATURE':
        print("ARM", o.name, len(o.data.bones))
