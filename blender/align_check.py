import bpy, math
from mathutils import Vector
R = r"C:\Users\Administrator\repos\metahuman-twin\export"
def scene(head, tag):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for f, col in ((head, (0.8, 0.8, 0.8, 1)), (r"\grooms\Hair_S_Messy_cards.fbx", (0.9, 0.1, 0.1, 1)), (r"\grooms\Eyebrows_M_Natural_cards.fbx", (0.1, 0.2, 0.9, 1))):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=R + f)
        for o in set(bpy.data.objects) - before:
            if o.type == 'MESH':
                o.color = col
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.color_type = 'OBJECT'
    sc.render.resolution_x = sc.render.resolution_y = 700
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.55
    for v, ang in (("front", 0), ("side", 90)):
        a = math.radians(ang)
        cam.location = Vector((2 * math.sin(a), -2 * math.cos(a), 1.55)); cam.rotation_euler = (math.radians(90), 0, a)
        sc.render.filepath = R + rf"\grooms\align_{tag}_{v}.png"
        bpy.ops.render.render(write_still=True)
scene(r"\grooms\MH_Groom_Head.fbx", "template")
scene(r"\fbx\David_Head.fbx", "david")
