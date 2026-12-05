import bpy, glob, os, math
from mathutils import Vector
D = r"C:\Users\Administrator\repos\metahuman-twin\export\diag2"
for f in sorted(glob.glob(D + r"\*.fbx")):
    tag = os.path.basename(f)[:-4]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    o = [x for x in bpy.data.objects if x.type == 'MESH'][0]; me = o.data; acc = {}
    for p in me.polygons:
        n = me.materials[p.material_index].name
        for vi in p.vertices: acc.setdefault(n, []).append(o.matrix_world @ me.vertices[vi].co)
    eyes = []
    for n, vs in acc.items():
        if "eye" in n.lower() and len(vs) > 1000 and "lash" not in n.lower():
            c = sum(vs, Vector()) / len(vs); eyes.append((n, c))
    print("EYES", tag, " | ".join(f"{n}:({c.x:.4f},{c.y:.4f},{c.z:.4f})" for n, c in eyes))
    if len(eyes) >= 2:
        L = max(eyes, key=lambda e: e[1].x)[1]; R = min(eyes, key=lambda e: e[1].x)[1]
        print("ASYM", tag, "dx_sym=%.4f dy=%.4f dz=%.4f ipd=%.4f" % (L.x + R.x, L.y - R.y, L.z - R.z, L.x - R.x))
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x = sc.render.resolution_y = 600
    hv = acc[max(acc, key=lambda k: len(acc[k]))]
    top = max(v.z for v in hv)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
    cam.data.lens = 85; cam.location = (0, -1.2, top - 0.12); cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
    sc.render.filepath = os.path.join(D, tag + ".png"); bpy.ops.render.render(write_still=True)
