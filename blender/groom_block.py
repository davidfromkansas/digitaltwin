# --- grooms: template-space cards warped onto David's head ---
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.interpolate import poly_3d_calc
GR = os.path.join(ROOT, "grooms")
GROOMS = [("Hair_S_Messy", Vector((0, 0, -0.11))), ("Eyebrows_M_Natural", Vector((0, 0, 0)))]
HAIR_RGB = (0.010, 0.008, 0.007)

def imp_mesh(path):
    b = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path)
    new = set(bpy.data.objects) - b
    mesh = [o for o in new if o.type == 'MESH'][0]
    for o in new:
        if o is not mesh: bpy.data.objects.remove(o)
    return mesh

def world_verts(o): return [o.matrix_world @ v.co for v in o.data.vertices]

def vert_uv_mat(o):
    me = o.data; uv = me.uv_layers[0].data; out = {}
    for p in me.polygons:
        for li in p.loop_indices:
            out.setdefault(me.loops[li].vertex_index, (uv[li].uv.copy(), p.material_index))
    return out

dhead = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("David_Head")][0]
tmpl = imp_mesh(os.path.join(GR, "MH_Groom_Head.fbx"))
src, dst = world_verts(tmpl), world_verts(dhead)
duv = vert_uv_mat(dhead); kds = {}
for mi in set(m for _, m in duv.values()):
    items = [(vi, uv) for vi, (uv, m) in duv.items() if m == mi]
    kd = KDTree(len(items))
    for vi, uv in items: kd.insert((uv.x, uv.y, 0), vi)
    kd.balance(); kds[mi] = kd
disp = [Vector() for _ in src]
for vi, (uv, mi) in vert_uv_mat(tmpl).items():
    if mi in kds:
        _, j, _ = kds[mi].find((uv.x, uv.y, 0)); disp[vi] = dst[j] - src[vi]
polys = [tuple(p.vertices) for p in tmpl.data.polygons]
bvh = BVHTree.FromPolygons(src, polys)
mdisp = sum((d.length for d in disp), 0.0) / len(disp)
print("GROOM template->David mean displacement %.4f m" % mdisp)

arm = dhead.parent if dhead.parent and dhead.parent.type == 'ARMATURE' else None
for name, off in GROOMS:
    o = imp_mesh(os.path.join(GR, f"{name}_cards.fbx")); o.name = name
    mw = o.matrix_world.copy(); o.parent = None
    for v in o.data.vertices:
        p = mw @ v.co + off
        loc, nrm, fi, d = bvh.find_nearest(p)
        ids = polys[fi]; w = poly_3d_calc([src[i] for i in ids], loc)
        v.co = p + sum((disp[i] * wi for i, wi in zip(ids, w)), Vector())
    o.matrix_world = mathutils.Matrix.Identity(4) if False else o.matrix_world.__class__.Identity(4)
    o.data.update()
    for uvl in list(o.data.uv_layers):
        if uvl.name != "UVmap_0": o.data.uv_layers.remove(uvl)
    m = bpy.data.materials.new(name + "_Mat"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(GR, f"{name}_CardsAtlas_Attribute.tga"))
    t.image.colorspace_settings.name = 'Non-Color'
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(t.outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Alpha"])
    ramp = nt.nodes.new("ShaderNodeMix"); ramp.data_type = 'RGBA'
    ramp.inputs[6].default_value = (*HAIR_RGB, 1); ramp.inputs[7].default_value = (HAIR_RGB[0] * 4, HAIR_RGB[1] * 4, HAIR_RGB[2] * 4, 1)
    nt.links.new(sep.outputs[1], ramp.inputs[0]); nt.links.new(ramp.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.38
    bsdf.inputs["Coat Weight"].default_value = 0.15
    if hasattr(m, "surface_render_method"): m.surface_render_method = 'DITHERED'
    o.data.materials.clear(); o.data.materials.append(m)
    if arm and "head" in arm.data.bones:
        w = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = "head"; o.matrix_world = w
    print("GROOM", name, len(o.data.vertices), "parent", o.parent_bone if o.parent else None)
bpy.data.objects.remove(tmpl)
