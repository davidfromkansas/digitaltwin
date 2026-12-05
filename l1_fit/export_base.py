"""Blender: export base head (take-1 MetaHuman fit) verts/faces/materials + MediaPipe-pixel raycast hits for a front render."""
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
fbx, out = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]
me = head.data; mw = head.matrix_world
V = np.array([mw @ v.co for v in me.vertices], dtype=np.float64)
N = np.array([(mw.to_3x3() @ v.normal).normalized() for v in me.vertices])
me.calc_loop_triangles()
F = np.array([t.vertices[:] for t in me.loop_triangles]); FM = np.array([t.material_index for t in me.loop_triangles])
mats = [m.name if m else "" for m in me.materials]
from mathutils.bvhtree import BVHTree
occ = [i for i, m in enumerate(mats) if "hide" not in m.lower()]
bvh = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(f) for f, m in zip(F.tolist(), FM.tolist()) if m in occ])
vis = np.zeros(len(V), bool)
for ang in (0, -35, 35, -60, 60):
    a = math.radians(ang); d = Vector((math.sin(a), -math.cos(a), 0))
    for i in range(len(V)):
        if vis[i] or N[i] @ np.array(d) < 0.1: continue
        vis[i] = bvh.ray_cast(Vector(V[i]) + d * 2e-4, d)[0] is None
print("VIS", int(vis.sum()))
np.savez(os.path.join(out, "base.npz"), V=V, N=N, F=F, FM=FM, vis=vis)
json.dump({"mats": mats, "obj": head.name}, open(os.path.join(out, "base.json"), "w"))
# clay front render, pinhole camera 0.6 m in front of eye level
for m in me.materials:
    if not m: continue
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial")
    if "hide" in m.name.lower():
        s = nt.nodes.new("ShaderNodeBsdfTransparent")
    else:
        s = nt.nodes.new("ShaderNodeBsdfPrincipled"); eye = "eye" in m.name.lower()
        s.inputs["Base Color"].default_value = (0.05, 0.03, 0.02, 1) if eye else (0.75, 0.6, 0.5, 1)
    nt.links.new(s.outputs[0], o.inputs[0])
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 720; sc.render.resolution_y = 1280
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
zs = V[:, 2]; ctr = Vector((0, V[:, 1].mean(), float(np.percentile(zs, 99)) - 0.11))
cd = bpy.data.cameras.new("c"); cd.lens = 60; cd.sensor_width = 36; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = Vector((0, -0.9, ctr.z)); cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = os.path.join(out, "base_front.png"); bpy.ops.render.render(write_still=True)
bpy.context.view_layer.update()
P2 = np.array([world_to_camera_view(sc, cam, Vector(v))[:] for v in V])
np.save(os.path.join(out, "base_proj.npy"), P2)  # x,y in [0,1] (y up), z depth
