"""Blender: strand groom npz -> Alembic for Unreal's groom importer. Points are written in Unreal's frame (cm, x, -y, z of the Blender head), pre-rotated
so that Blender's Y-up Alembic conversion lands them there; import in Unreal with no rotation / scale. Widths in cm, tapering to the tip.
usage: blender -b --python l5_groom/export_abc.py -- <hair_groom.npz> <out.abc>"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(a[0]); S = g['STR'].astype(np.float64); n, k = S.shape[:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
U = np.stack([S[..., 0], -S[..., 1], S[..., 2]], -1) * 100      # Unreal cm
B = np.stack([U[..., 0], -U[..., 2], U[..., 1]], -1)            # Blender exporter writes (X, Z, -Y)
cv = bpy.data.hair_curves.new('David_Hair'); cv.add_curves([k] * n); cv.attributes['position'].data.foreach_set('vector', B.reshape(-1).tolist())
ra = cv.attributes.get('radius') or cv.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', (np.linspace(1, 0.3, k)[None] * g['RAD'][:, None] * 100).reshape(-1).astype(float).tolist())
ob = bpy.data.objects.new('David_Hair', cv); bpy.context.scene.collection.objects.link(ob); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.wm.alembic_export(filepath=a[1], selected=True, start=1, end=1, global_scale=1.0)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.alembic_import(filepath=a[1])
for o in bpy.data.objects:
    d = o.data; print('REIMPORT', o.name, o.type, type(d).__name__)
    if o.type == 'CURVES':
        p = np.zeros(len(d.points) * 3); d.attributes['position'].data.foreach_get('vector', p); p = p.reshape(-1, 3); print('REIMPORT curves', len(d.curves), 'points', len(d.points), 'bounds', p.min(0).round(1), p.max(0).round(1))
