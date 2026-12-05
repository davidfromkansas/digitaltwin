"""Blender: measure what the blink / jaw-open / smile shape keys and the jaw + lid bones do on a head FBX (lid gap, lip gap, mm)."""
import bpy, sys, json, math, numpy as np
fbx, fit = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
bl = np.load(fit)["lm_idx"]; kbs = head.data.shape_keys.key_blocks; n = len(head.data.vertices); M = np.array(head.matrix_world)
def pts():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = head.evaluated_get(dg); me = ev.to_mesh()
    b = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", b); ev.to_mesh_clear(); p = b.reshape(-1, 3); return p @ M[:3, :3].T + M[:3, 3]
def gaps(P):
    g = lambda a, b: round(float(np.linalg.norm(P[bl[a]] - P[bl[b]]) * 1000), 2)
    return dict(lidL=g(159, 145), lidR=g(386, 374), lip=g(13, 14), mouth_w=g(61, 291), chin_z=round(float(P[bl[152], 2] * 1000), 1))
def reset():
    for k in kbs: k.value = 0
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
out = {}; reset(); P0 = pts(); out["neutral"] = gaps(P0)
names = [k.name for k in kbs]; out["keys_like"] = [x for x in names if any(s in x.lower() for s in ("blink", "jaw_open", "jawopen", "cornerpull"))][:20]
for nm in out["keys_like"]:
    reset(); kbs[nm].value = 1; P = pts(); d = np.linalg.norm(P - P0, axis=1); out[nm] = dict(gaps(P), maxd=round(float(d.max() * 1000), 1), moved=int((d > 5e-4).sum()))
for bn, rot in (("FACIAL_C_Jaw", (math.radians(20), 0, 0)), ("FACIAL_L_EyelidUpperA", (math.radians(38), 0, 0))):
    reset(); arm.pose.bones[bn].rotation_euler = rot; P = pts(); d = np.linalg.norm(P - P0, axis=1); out["bone " + bn] = dict(gaps(P), maxd=round(float(d.max() * 1000), 1), moved=int((d > 5e-4).sum()))
# eye bones vs eyeball centres
A = np.array(arm.matrix_world)
for bn in ("FACIAL_L_Eye", "FACIAL_R_Eye"):
    if bn in arm.data.bones:
        h = A[:3, :3] @ np.array(arm.data.bones[bn].head_local) + A[:3, 3]; out[bn] = np.round(h * 1000, 1).tolist()
me = head.data; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
for i, m in enumerate(me.materials):
    if m and "eye" in m.name.lower() and "lash" not in m.name.lower():
        vs = np.unique(np.concatenate([np.array(p.vertices) for p in me.polygons if p.material_index == i])); out["ball " + m.name] = np.round(P0[vs].mean(0) * 1000, 1).tolist()
print("RIGDIAG " + json.dumps(out))
