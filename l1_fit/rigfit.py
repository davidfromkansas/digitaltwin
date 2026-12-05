"""Blender: L2 rig update. The L1 fit moves the skin but leaves the 874 joints at the template positions, so pivots (eyes, lids,
jaw, lips) no longer sit under the surface they drive. Each facial joint is translated by the skin-weighted mean displacement of
the vertices it deforms (eye joints therefore ride their eyeball); joints without weights take the mean shift of their children,
else their parent's. Orientation, hierarchy, weights and the 858 shape keys are untouched.
usage: blender -b --python l1_fit/rigfit.py -- fitted_head.fbx fit.npz out.fbx"""
import bpy, sys, json, numpy as np
fbx, fit, out = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
d = np.load(fit); disp_w = d["V"] - d["V0"]; n = len(disp_w); assert len(head.data.vertices) == n
Ainv = np.array(arm.matrix_world.inverted().to_3x3()); disp = disp_w @ Ainv.T  # armature-local
gname = {g.index: g.name for g in head.vertex_groups}; acc = {}; wsum = {}
for v in head.data.vertices:
    for g in v.groups:
        if g.weight > 0:
            nm = gname[g.group]; acc[nm] = acc.get(nm, 0) + g.weight * disp[v.index]; wsum[nm] = wsum.get(nm, 0) + g.weight
delta = {nm: acc[nm] / wsum[nm] for nm in acc if nm.startswith("FACIAL_") and wsum[nm] > 1e-6}
bones = arm.data.bones; fac = [b.name for b in bones if b.name.startswith("FACIAL_")]
for _ in range(6):  # fill unweighted facial joints: children first, then parent
    for nm in fac:
        if nm in delta: continue
        ch = [delta[c.name] for c in bones[nm].children if c.name in delta]
        if ch: delta[nm] = np.mean(ch, 0)
    for nm in fac:
        if nm not in delta and bones[nm].parent and bones[nm].parent.name in delta: delta[nm] = delta[bones[nm].parent.name]
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
from mathutils import Vector
for eb in arm.data.edit_bones: eb.use_connect = False
mv = []
for eb in arm.data.edit_bones:
    if eb.name in delta:
        t = Vector(delta[eb.name].tolist()); eb.head += t; eb.tail += t; mv.append(np.linalg.norm(delta[eb.name]))
bpy.ops.object.mode_set(mode='OBJECT')
sc = float(np.linalg.norm(np.array(arm.matrix_world.to_3x3())[:, 0])); mv = np.array(mv) * sc * 1000
print("RIGFIT " + json.dumps(dict(bones=len(bones), facial=len(fac), moved=len(mv), unmoved_facial=len([f for f in fac if f not in delta]), shift_mm_med=round(float(np.median(mv)), 2), shift_mm_max=round(float(mv.max()), 2), shape_keys=len(head.data.shape_keys.key_blocks) - 1)))
bpy.ops.export_scene.fbx(filepath=out, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE')
