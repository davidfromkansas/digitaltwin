import bpy, os, json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"C:\Users\Administrator\repos\metahuman-twin\export\fbx_v4\David_Head.fbx")
head = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("David_Head")][0]
me = head.data; mw = head.matrix_world
# Find eye centers (material 3 and 4)
eye_c = []
for mi in (3, 4):
    vs = set()
    for p in me.polygons:
        if p.material_index == mi:
            vs.update(p.vertices)
    ws = [mw @ me.vertices[i].co for i in vs]
    c = sum(ws, Vector()) / len(ws)
    eye_c.append(c)
    print(f"EYE {mi}: {c.x:.4f} {c.y:.4f} {c.z:.4f}")
# Head skin bbox
hvs = set()
for p in me.polygons:
    if p.material_index == 0: hvs.update(p.vertices)
hws = [mw @ me.vertices[i].co for i in hvs]
print("HEAD_X", min(v.x for v in hws), max(v.x for v in hws))
print("HEAD_Y", min(v.y for v in hws), max(v.y for v in hws))
print("HEAD_Z", min(v.z for v in hws), max(v.z for v in hws))
# Render fast workbench/cycles clay from front matching 720x1280 at 45mm lens
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 16
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'CUDA'; prefs.get_devices()
for d in prefs.devices: d.use = d.type != 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.film_transparent = True
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 44.4; cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = 36.0
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
mid = (eye_c[0] + eye_c[1]) * 0.5
# Place camera so IPD (~0.0696m) matches David's IPD in f36
cam.location = Vector((mid.x, mid.y - 0.52, mid.z - 0.015))
cam.rotation_euler = (1.5708, 0, 0)
lt_d = bpy.data.lights.new("L", 'AREA'); lt_d.energy = 80; lt_d.size = 0.8
lt = bpy.data.objects.new("L", lt_d); sc.collection.objects.link(lt); lt.location = Vector((0.2, -0.7, 1.8)); lt.rotation_euler = (1.2, 0, 0.3)
# Hide hide-mats
for m in head.data.materials:
    if not m: continue
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if "Hide" in m.name:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr.outputs[0], out.inputs[0])
    else:
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (0.7,0.7,0.7,1) if "Eye" not in m.name else (0.05,0.03,0.02,1)
        nt.links.new(bs.outputs[0], out.inputs[0])
sc.render.filepath = r"C:\Users\Administrator\repos\metahuman-twin\takes\ref\v4_clay.png"
bpy.ops.render.render(write_still=True)
