import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    ws = [o.matrix_world @ v.co for v in list(o.data.vertices)[::max(1, len(o.data.vertices)//2000)]]
    c = sum(ws, Vector()) / len(ws)
    print("OBJ", o.name, len(o.data.vertices), o.hide_render, [m.name if m else None for m in o.data.materials][:8], tuple(round(x, 3) for x in c), "par", o.parent.name if o.parent else None)
