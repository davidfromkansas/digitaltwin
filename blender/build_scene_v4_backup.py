"""Build David's MetaHuman Blender scene from the Unreal FBX + DCC maps."""
import bpy, math, os
from mathutils import Vector
ROOT = r"C:\Users\Administrator\repos\metahuman-twin\export"
MAPS = os.path.join(ROOT, "David_DCC", "David", "Maps")
OUT = os.path.join(ROOT, "David_MetaHuman.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "fbx", "David_Head.fbx"))
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "fbx", "David_Body.fbx"))

def img(name, data=False):
    p = os.path.join(MAPS, name)
    if not os.path.exists(p): return None
    i = bpy.data.images.load(p, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i

SETS = {  # material keyword -> (basecolor, normal, srmf)
    "Head": ("Head_Basecolor.png", "Head_Normal.png", "Head_SRMF.png"),
    "Body": ("Body_Basecolor.png", "Body_Normal.png", "Body_SRMF.png"),
    "Teeth": ("Teeth_Color.png", "Teeth_Normal.png", None),
    "Eye": ("Eyes_Color.png", "Eyes_Normal.png", None),
    "Eyelash": ("Eyelashes_Color.png", None, None),
}

def build(mat, bc, nm, srmf):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Roughness"].default_value = 0.5
    if "eye" in mat.name.lower() and "lash" not in mat.name.lower():
        bsdf.inputs["Roughness"].default_value = 0.04
        bsdf.inputs["Coat Weight"].default_value = 0.0
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
    if "Head" in mat.name or "Body" in mat.name:
        bsdf.inputs["Subsurface Weight"].default_value = 0.15
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    if bc and (i := img(bc)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = i
        if "Head" in mat.name or "Body" in mat.name:
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Hue"].default_value = 0.51; hs.inputs["Saturation"].default_value = 1.15; hs.inputs["Value"].default_value = 0.9
            nt.links.new(t.outputs[0], hs.inputs["Color"]); nt.links.new(hs.outputs[0], bsdf.inputs["Base Color"])
        else:
            nt.links.new(t.outputs[0], bsdf.inputs["Base Color"])
    if nm and (i := img(nm, True)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = i
        n = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(t.outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], bsdf.inputs["Normal"])
    if srmf and (i := img(srmf, True)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = i
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])

def hide(mat):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(tr.outputs[0], out.inputs[0])
    if hasattr(mat, "surface_render_method"): mat.surface_render_method = 'DITHERED'

for m in bpy.data.materials:
    if "Hide" in m.name: hide(m); continue
    for key, s in SETS.items():
        if key.lower() in m.name.lower():
            build(m, *s); break


def lashes(mat):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Base Color"].default_value = (0.008, 0.006, 0.005, 1); bsdf.inputs["Roughness"].default_value = 0.5
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img("Eyelashes_Color.png")
    nt.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
    if hasattr(mat, "surface_render_method"): mat.surface_render_method = 'DITHERED'

def darken_eyes(mat):
    nt = mat.node_tree; bsdf = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    lk = bsdf.inputs["Base Color"].links
    if not lk: return
    g = nt.nodes.new("ShaderNodeGamma"); g.inputs[1].default_value = 1.5
    nt.links.new(lk[0].from_socket, g.inputs[0]); nt.links.new(g.outputs[0], bsdf.inputs["Base Color"])

_head = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("David_Head")][0]
lashes(_head.data.materials[6])
for i in (3, 4): darken_eyes(_head.data.materials[i])

# --- grooms: template-space cards warped onto David's head ---
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.interpolate import poly_3d_calc
GR = os.path.join(ROOT, "grooms")
GROOMS = [("Hair_S_Messy", Vector((0, 0, -0.11))), ("Eyebrows_M_Natural", Vector((0, 0, 0)))]
HAIR_RGB = (0.018, 0.014, 0.011)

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
    o.matrix_world = o.matrix_world.__class__.Identity(4)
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
    am = nt.nodes.new("ShaderNodeMath"); am.operation = 'MULTIPLY'
    am.inputs[1].default_value = 0.35 if "Eyebrows" in name else 1.0
    nt.links.new(sep.outputs[0], am.inputs[0]); nt.links.new(am.outputs[0], bsdf.inputs["Alpha"])
    ramp = nt.nodes.new("ShaderNodeMix"); ramp.data_type = 'RGBA'
    ramp.inputs[6].default_value = ((0.03, 0.022, 0.016, 1) if "Eyebrows" in name else (*HAIR_RGB, 1)); ramp.inputs[7].default_value = (HAIR_RGB[0] * 1.8, HAIR_RGB[1] * 1.8, HAIR_RGB[2] * 1.8, 1)
    nt.links.new(sep.outputs[1], ramp.inputs[0]); nt.links.new(ramp.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    if hasattr(m, "surface_render_method"): m.surface_render_method = 'DITHERED'
    o.data.materials.clear(); o.data.materials.append(m)
    if arm and "head" in arm.data.bones:
        w = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = "head"; o.matrix_world = w
    print("GROOM", name, len(o.data.vertices), "parent", o.parent_bone if o.parent else None)
bpy.data.objects.remove(tmpl)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'GPU'
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = kind; prefs.get_devices()
        if any(d.type == kind for d in prefs.devices): break
    except Exception: pass
for d in prefs.devices: d.use = d.type != 'CPU'
sc.cycles.samples = 128
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.055, 0.06, 1)

def light(name, loc, energy, size):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 1.6)) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
light("Key", (0.9, -1.2, 2.0), 150, 1.0)
light("Fill", (-1.2, -0.9, 1.6), 50, 1.5)
light("Rim", (0.0, 1.2, 2.0), 80, 0.8)

cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85

def shot(tag, ang):
    a = math.radians(ang); d = 1.15
    cam.location = Vector((d * math.sin(a), -d * math.cos(a), 1.6))
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = os.path.join(ROOT, f"preview_{tag}.png")
    bpy.ops.render.render(write_still=True)

shot("front", 0); shot("threeq", 35)
shot("front_final", 0)
for im in list(bpy.data.images):
    if im.source == 'FILE' and not (im.filepath and os.path.isfile(bpy.path.abspath(im.filepath))):
        bpy.data.images.remove(im)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
