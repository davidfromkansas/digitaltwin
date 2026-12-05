import bpy, os
from mathutils import Vector
sc = bpy.context.scene
b = [o for o in bpy.data.objects if o.name.startswith('Eyebrows')][0]; ws = [b.matrix_world @ v.co for v in b.data.vertices]; c = sum(ws, Vector()) / len(ws); print('BROWC', c)
cam = sc.camera; cam.location = Vector((c.x, c.y - 0.35, c.z)); cam.rotation_euler = (1.5708, 0, 0)
cam.data.lens = 85; sc.render.resolution_x = 900; sc.render.resolution_y = 450; sc.cycles.samples = 64
for o in bpy.data.objects:
    if o.name.startswith("Eyebrows"):
        m = o.active_material; n = [x for x in m.node_tree.nodes if x.type == 'MATH'][0]
        print("BROWMAT", m.name, [(l.from_node.name, l.to_socket.name) for l in m.node_tree.links])
sc.cycles.transparent_max_bounces = 128; print("TB", sc.cycles.transparent_max_bounces)
for a in (1.0, 1.8):
    n.inputs[1].default_value = a
    sc.render.filepath = os.path.abspath(f"export/brow_a{a}.png"); bpy.ops.render.render(write_still=True)
