import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"C:\Users\Administrator\repos\metahuman-twin\export\fbx\David_Head.fbx")
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'MATERIAL'
sc.render.resolution_x = sc.render.resolution_y = 1024
for m in bpy.data.materials:
    m.diffuse_color = (0,0,0,0) if 'Hide' in m.name else ((0.9,0.9,0.95,1) if 'Eye' in m.name else (0.75,0.62,0.55,1))
    if 'Hide' in m.name: m.blend_method = 'BLEND' if hasattr(m,'blend_method') else None
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85
for name, ang in (("front", 0), ("threeq", 35), ("side", 90)):
    a = math.radians(ang); d = 1.1
    cam.location = Vector((d*math.sin(a), -d*math.cos(a), 1.62))
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = rf"C:\Users\Administrator\repos\metahuman-twin\export\preview_clay_{name}.png"
    bpy.ops.render.render(write_still=True)
