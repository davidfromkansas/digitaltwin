"""Reopen the saved groom scene and check that the strand grooms follow the head bone: blender -b <scene.blend> --python l5_groom/check_blend.py"""
import bpy, math, json, numpy as np
from mathutils import Matrix
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); pb = arm.pose.bones["head"]; out = {}
def pos(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); p = np.zeros(len(e.data.points) * 3); e.data.attributes["position"].data.foreach_get("vector", p); p = p.reshape(-1, 3)
    M = np.array(e.matrix_world); return p @ M[:3, :3].T + M[:3, 3]
G = [o for o in bpy.data.objects if o.type == "CURVES"]; a = {o.name: pos(o) for o in G}; hw0 = np.array(arm.matrix_world @ pb.matrix)
pb.rotation_mode = "XYZ"; pb.rotation_euler = (0, 0, math.radians(30)); bpy.context.view_layer.update(); hw1 = np.array(arm.matrix_world @ pb.matrix); D = hw1 @ np.linalg.inv(hw0)
for o in G:
    b = pos(o); exp = a[o.name] @ D[:3, :3].T + D[:3, 3]; out[o.name] = dict(curves=len(o.data.curves), moved_mm_max=round(float(np.linalg.norm(b - a[o.name], axis=1).max() * 1000), 1), err_vs_bone_mm_max=round(float(np.linalg.norm(b - exp, axis=1).max() * 1000), 4), material=o.data.materials[0].name)
out["meshes"] = {o.name: [len(o.data.vertices), len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0, o.parent_bone] for o in bpy.data.objects if o.type == "MESH"}; out["bones"] = len(arm.data.bones)
out["images"] = {i.name: bool(i.packed_file) for i in bpy.data.images}; print("CHECK", json.dumps(out))
