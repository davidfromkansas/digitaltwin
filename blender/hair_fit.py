import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R = r"C:\Users\Administrator\repos\metahuman-twin\export"
bpy.ops.wm.read_factory_settings(use_empty=True)
def imp(f):
    b = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=R + f)
    return [o for o in set(bpy.data.objects) - b if o.type == 'MESH'][0]
head = imp(r"\grooms\MH_Groom_Head.fbx")
bvh = BVHTree.FromPolygons([head.matrix_world @ v.co for v in head.data.vertices], [tuple(p.vertices) for p in head.data.polygons])
for name in sys.argv[sys.argv.index("--") + 1:]:
    o = imp(rf"\grooms\{name}_cards.fbx")
    pts = [o.matrix_world @ v.co for v in o.data.vertices][::7]
    best = None
    for dz in [x / 100 for x in range(-25, 6)]:
        for dy in [x / 100 for x in range(-6, 7, 2)]:
            off = Vector((0, dy, dz)); inside = 0; ds = []
            for p in pts:
                q = p + off
                loc, nrm, i, d = bvh.find_nearest(q)
                if loc is None: continue
                if (q - loc).dot(nrm) < 0: inside += 1
                ds.append(d)
            ds.sort(); near = sum(ds[:len(ds) // 3]) / (len(ds) // 3)
            score = inside / len(pts) * 0.2 + near
            if best is None or score < best[0]: best = (score, dy, dz, inside / len(pts), near)
    print("FIT", name, "dy=%.2f dz=%.2f inside=%.3f near=%.4f" % best[1:])
