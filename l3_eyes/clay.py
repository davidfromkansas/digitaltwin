"""Blender: clay render of the neutral head mesh around his right eye (geometry-only check for lid ridges). args: npz out.png"""
import bpy, sys, numpy as np, math
a = sys.argv[sys.argv.index('--') + 1:]; d = np.load(a[0]); P = d['P_head_lod0_mesh'].astype(float); F = d['F_head_lod0_mesh'] if 'F_head_lod0_mesh' in d else np.load('l3_eyes/dna_fit54t_neutral.npz')['F_head_lod0_mesh']
E_ = np.load('l3_eyes/dna_fit54t_neutral.npz')['P_eyeLeft_lod0_mesh']; c = (E_.min(0) + E_.max(0)) / 2
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('h'); me.from_pydata(P.tolist(), [], F.tolist()); me.update(); o = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(o)
for p in me.polygons: p.use_smooth = True
m = bpy.data.materials.new('c'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.6, .6, .6, 1); b.inputs['Roughness'].default_value = .35; me.materials.append(m)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.scene.collection.objects.link(cam); cam.location = (c[0], c[1] + .4, c[2] + 60); cam.data.lens = 300; cam.data.clip_end = 1000
l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.rotation_euler = (math.radians(-50), 0, 0); l.data.energy = 3; bpy.context.scene.collection.objects.link(l)
s = bpy.context.scene; s.camera = cam; s.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
s.render.resolution_x = 1000; s.render.resolution_y = 500; s.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
