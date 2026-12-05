"""Blender: split a fitted head FBX into static template meshes (head skin, left eye, right eye, teeth) for MetaHuman Character
'import from template'. usage: blender -b --python l1_fit/export_tmpl.py -- head.fbx out_dir tag"""
import bpy, sys, os, json, numpy as np
fbx, out, tag = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]
mats = [m.name if m else "" for m in head.data.materials]; mi = np.empty(len(head.data.polygons), np.int32); head.data.polygons.foreach_get("material_index", mi)
info = {"materials": {mats[i]: int((mi == i).sum()) for i in range(len(mats))}}
bpy.context.view_layer.objects.active = head; head.select_set(True)
head.shape_key_clear(); [head.modifiers.remove(m) for m in list(head.modifiers)]
mw = head.matrix_world.copy(); head.parent = None; head.matrix_world = mw
xs = {i: float(np.mean([head.data.vertices[v].co.x for p in head.data.polygons if p.material_index == i for v in p.vertices][:300] or [0])) for i in range(len(mats))}
def part(name, idxs):
    for o in bpy.data.objects: o.select_set(False)
    ob = head.copy(); ob.data = head.data.copy(); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    import bmesh; bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in idxs], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(ob.data); nv = len(bm.verts); bm.free()
    ob.name = name; p = os.path.join(out, f"{name}_{tag}.fbx")
    bpy.ops.export_scene.fbx(filepath=p, use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE', bake_anim=False)
    info[name] = nv; bpy.data.objects.remove(ob)
low = [m.lower() for m in mats]
skin = [i for i, m in enumerate(low) if "head" in m or "skin" in m]; eyes = sorted([i for i, m in enumerate(low) if "eye" in m and "lash" not in m and "shell" not in m and "edge" not in m and "occl" not in m], key=lambda i: xs[i])
teeth = [i for i, m in enumerate(low) if "teeth" in m]
info["sel"] = dict(skin=[mats[i] for i in skin], eyes=[mats[i] for i in eyes], teeth=[mats[i] for i in teeth], eye_x=[xs[i] for i in eyes])
if skin: part("TmplHead", skin)
if len(eyes) == 2: part("TmplEyeNegX", [eyes[0]]); part("TmplEyePosX", [eyes[1]])
if teeth: part("TmplTeeth", teeth)
print("TMPL " + json.dumps(info))
