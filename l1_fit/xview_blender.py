"""Blender: render head FBX with per-vertex emission colours through calibrated cameras. args: fbx job.json"""
import bpy, sys, json, numpy as np
from mathutils import Matrix
fbx, jobp = sys.argv[-2:]; job = json.load(open(jobp))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]; me = head.data
att = me.color_attributes.new("xcol", 'FLOAT_COLOR', 'POINT')
for m in me.materials:
    if not m: continue
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); nm = m.name.lower()
    if "hide" in nm or "lash" in nm: s = nt.nodes.new("ShaderNodeBsdfTransparent")
    elif "teeth" in nm:
        s = nt.nodes.new("ShaderNodeEmission"); s.inputs[0].default_value = (0.03, 0.02, 0.02, 1)
    else:
        s = nt.nodes.new("ShaderNodeEmission"); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "xcol"; nt.links.new(a.outputs["Color"], s.inputs[0])
    nt.links.new(s.outputs[0], o.inputs[0])
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.device = 'GPU'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'CUDA'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
sc.view_settings.view_transform = 'Standard'; W, H = 720, 1280; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = True
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
for j in job["renders"]:
    col = np.load(j["colors"]).astype(np.float32); att.data.foreach_set("color", np.c_[col, np.ones(len(col))].ravel()); me.update()
    R = np.array(j["R"]); t = np.array(j["t"]); fx, fy, cx, cy = j["K"]
    M = np.eye(4); M[:3, :3] = R @ np.diag([1, -1, -1]); M[:3, 3] = t
    cam.matrix_world = Matrix(M.tolist()); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = fx / W * 36; cd.clip_start = 0.01
    cd.shift_x = -(cx - W / 2) / W; cd.shift_y = (cy - H / 2) / W
    sc.render.filepath = j["out"]; bpy.ops.render.render(write_still=True)
