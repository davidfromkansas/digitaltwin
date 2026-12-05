import bpy, os
GR = r"C:\Users\Administrator\repos\metahuman-twin\export\grooms"
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in ("MH_Groom_Head", "Hair_S_Messy_cards", "Hair_S_BrushCut_cards", "Hair_S_Casual_cards", "Eyebrows_M_Natural_cards"):
    b = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(GR, n + ".fbx"))
    for o in set(bpy.data.objects) - b:
        if o.type != 'MESH': continue
        ws = [o.matrix_world @ v.co for v in o.data.vertices]
        mn = [min(w[i] for w in ws) for i in range(3)]; mx = [max(w[i] for w in ws) for i in range(3)]
        print("BBOX", n, o.name, len(ws), ["%.3f" % a for a in mn], ["%.3f" % a for a in mx])
