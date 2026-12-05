"""Blender: render a head FBX (in L1 frame) through the calibrated capture cameras. args: fbx views.json outdir"""
import bpy, sys, json, os, numpy as np
from mathutils import Matrix
fbx, vj, out = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]
for m in head.data.materials:
    if not m: continue
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); nm = m.name.lower()
    if "hide" in nm or "lash" in nm: s = nt.nodes.new("ShaderNodeBsdfTransparent")
    else:
        s = nt.nodes.new("ShaderNodeBsdfPrincipled"); s.inputs["Base Color"].default_value = (0.04, 0.02, 0.01, 1) if "eye" in nm else (0.72, 0.6, 0.52, 1); s.inputs["Roughness"].default_value = 0.6
    nt.links.new(s.outputs[0], o.inputs[0])
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.view_settings.view_transform = 'Standard'; sc.cycles.device = 'GPU'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'CUDA'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
W, H = 720, 1280; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.08
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
ld = bpy.data.lights.new("l", 'AREA'); ld.energy = 5; ld.size = 0.15; lt = bpy.data.objects.new("l", ld); sc.collection.objects.link(lt)
for k, v in json.load(open(vj)).items():
    R = np.array(v["R"]); t = np.array(v["t"]); fx, fy, cx, cy = v["K"]
    M = np.eye(4); M[:3, :3] = R @ np.diag([1, -1, -1]); M[:3, 3] = t
    cam.matrix_world = Matrix(M.tolist()); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = fx / W * 36
    cd.shift_x = -(cx - W / 2) / W; cd.shift_y = (cy - H / 2) / W; cd.clip_start = 0.01
    M2 = M.copy(); M2[:3, 3] = t + M[:3, :3] @ np.array([0.22, 0.25, 0.05]); lt.matrix_world = Matrix(M2.tolist())
    sc.render.filepath = os.path.join(out, f"view_{k}.png"); bpy.ops.render.render(write_still=True)
