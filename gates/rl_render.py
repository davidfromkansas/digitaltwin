"""Render RigLogic-evaluated expressions (rl_eval.py output) as a grey contact sheet. blender -b --python rl_render.py -- <rl.npz> <out.jpg>"""
import bpy, sys, os, numpy as np
from mathutils import Vector
src, out = sys.argv[-2], sys.argv[-1]; d = np.load(src); tags = os.environ["RL_TAGS"].split(",") if os.environ.get("RL_TAGS") else ["neutral", "blink", "jaw_open", "smile", "brows_up", "look_left", "pucker"]
MOUTH = bool(os.environ.get("RL_MOUTH"))  # close-up on the mouth, with an added profile view
parts = {"head_lod0_mesh": (0.8, 0.74, 0.7), "teeth_lod0_mesh": (0.9, 0.9, 0.85), "eyeLeft_lod0_mesh": (0.25, 0.18, 0.14), "eyeRight_lod0_mesh": (0.25, 0.18, 0.14)}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
conv = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) * 0.01  # DNA: cm, y-up -> Blender: m, z-up
objs = {}
for nm, col in parts.items():
    me = bpy.data.meshes.new(nm); me.from_pydata(conv(d[f"neutral__{nm}"].astype(float)).tolist(), [], d[f"F__{nm}"].tolist()); me.update()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(nm, me); sc.collection.objects.link(ob); mat = bpy.data.materials.new(nm); mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.6; me.materials.append(mat); objs[nm] = ob
N = conv(d["neutral__head_lod0_mesh"].astype(float)); eyes = conv(np.concatenate([d["neutral__eyeLeft_lod0_mesh"], d["neutral__eyeRight_lod0_mesh"]]).astype(float)); c = eyes.mean(0)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 260 if MOUTH else 85
def aim(loc):
    cam.location = loc; cam.rotation_euler = (Vector((c[0], c[1], c[2] - (0.068 if MOUTH else 0.035))) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
for i, (loc, e) in enumerate((((0.5, -1.0, 0.6), 4.0), ((-0.8, -0.6, 0.1), 1.5))):
    l = bpy.data.objects.new(f"l{i}", bpy.data.lights.new(f"l{i}", 'SUN')); l.data.energy = e; sc.collection.objects.link(l)
    l.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.05, 1); sc.world = w
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x, sc.render.resolution_y = (640, 520) if MOUTH else (420, 520); tmp = os.path.dirname(out); files = []
views = [("front", (c[0], c[1] - 0.75, c[2] - 0.035)), ("three_quarter", (c[0] + 0.45, c[1] - 0.6, c[2] - 0.035))]
if MOUTH: views = [("mfront", (c[0], c[1] - 0.75, c[2] - 0.068)), ("mthree_quarter", (c[0] + 0.45, c[1] - 0.6, c[2] - 0.068)), ("mprofile", (c[0] + 0.75, c[1] - 0.08, c[2] - 0.068))]
for view, loc in views:
    aim(loc)
    for t in tags:
        for nm, ob in objs.items():
            ob.data.vertices.foreach_set("co", conv(d[f"{t}__{nm}"].astype(float)).ravel()); ob.data.update()
        sc.render.filepath = os.path.join(tmp, f"_rl_{view}_{t}.png"); bpy.ops.render.render(write_still=True); files.append(sc.render.filepath)
import json; json.dump(dict(files=files, tags=tags), open(os.path.join(tmp, "_rl_mouth_files.json" if MOUTH else "_rl_files.json"), "w")); print("RLRENDER", len(files))
