import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in ("Eyebrows_M_Natural_cards", "Hair_S_BrushCut_cards"):
    bpy.ops.import_scene.fbx(filepath=rf"C:\Users\Administrator\repos\metahuman-twin\export\grooms\{n}.fbx")
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for l in o.data.uv_layers:
        us = [d.uv for d in l.data]
        print("UV", o.name, l.name, len(us), "u", round(min(u.x for u in us), 3), round(max(u.x for u in us), 3), "v", round(min(u.y for u in us), 3), round(max(u.y for u in us), 3))
