"""Build David's MetaHuman Blender scene using clean v4 Identity fit + real photo UV projection + likeness hair/brows/eyes."""
import bpy, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.interpolate import poly_3d_calc

ROOT = r"C:\Users\Administrator\repos\metahuman-twin\export"
FBX_DIR = os.path.join(ROOT, "fbx_v4")
MAPS = os.path.join(ROOT, "David_DCC_v4", "David", "Maps")
CUSTOM_MAPS = os.path.join(ROOT, "David_Maps_Custom")
OUT = os.environ.get("TWIN_OUT", os.path.join(ROOT, "test_v10.blend"))
TAG = os.environ.get("TWIN_TAG", "v10_")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(FBX_DIR, "David_Head.fbx"))
bpy.ops.import_scene.fbx(filepath=os.path.join(FBX_DIR, "David_Body.fbx"))

def img(name, data=False, custom=False):
    p = os.path.join(CUSTOM_MAPS if custom else MAPS, name)
    if not os.path.exists(p):
        p = os.path.join(MAPS, name)
    if not os.path.exists(p): return None
    i = bpy.data.images.load(p, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i

SETS = {
    "Head": ("Head_Basecolor_pbr.png", "Head_Normal.png", "Head_SRMF.png", True),
    "Body": ("Body_Basecolor_pbr.png", "Body_Normal.png", "Body_SRMF.png", True),
    "Teeth": ("Teeth_Color.png", "Teeth_Normal.png", None, False),
    "Eye": ("Eyes_Color.png", None, None, True),
    "Eyelash": ("Eyelashes_Color.png", None, None, False),
}

def build(mat, bc, nm, srmf, custom):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Roughness"].default_value = 0.5
    if "eye" in mat.name.lower() and "lash" not in mat.name.lower():
        bsdf.inputs["Roughness"].default_value = 0.02
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.008
        bsdf.inputs["Specular IOR Level"].default_value = 0.55
    if "Head" in mat.name or "Body" in mat.name:
        bsdf.inputs["Subsurface Weight"].default_value = 0.12
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        bsdf.inputs["Specular IOR Level"].default_value = 0.42
    if bc and (i := img(bc, data=False, custom=custom)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = i
        nt.links.new(t.outputs[0], bsdf.inputs["Base Color"])
    if nm and (i := img(nm, data=True, custom=False)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = i
        n = nt.nodes.new("ShaderNodeNormalMap")
        n.inputs["Strength"].default_value = 0.75 if ("Head" in mat.name or "Body" in mat.name) else 1.0
        nt.links.new(t.outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], bsdf.inputs["Normal"])
    if srmf and (i := img(srmf, data=True, custom=False)):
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

dhead = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("David_Head")][0]
lashes(dhead.data.materials[6])

def sculpt_basis(head):
    if not head.data.shape_keys: return
    basis = head.data.shape_keys.key_blocks[0]
    mw = head.matrix_world; inv = mw.inverted()
    skin_v = set()
    for p in head.data.polygons:
        if p.material_index == 0: skin_v.update(p.vertices)
    for vi in skin_v:
        w = mw @ basis.data[vi].co
        # 1. Gentle cheek width boost (+2.8mm max around cheeks) to match overlay_v4.jpg
        if 1.50 < w.z < 1.63 and abs(w.x) > 0.035 and w.y < 0.0:
            wz = math.exp(-((w.z - 1.565) / 0.045) ** 2)
            wx = min(1.0, (abs(w.x) - 0.035) / 0.035)
            wy = min(1.0, max(0.0, (-0.01 - w.y) / 0.05))
            w.x += math.copysign(0.0028 * wz * wx * wy, w.x)
        # 2. Gentle upper eyelid lift (+1.4mm) for open rounded eyes
        for ex in (-0.0355, 0.0340):
            dx = w.x - ex; dz = w.z - 1.6175; dy = w.y - (-0.112)
            if abs(dx) < 0.018 and abs(dz) < 0.010 and dy < 0.020:
                g = math.exp(-(dx / 0.011) ** 2 - (dz / 0.0055) ** 2)
                w.z -= 0.0006 * g
        basis.data[vi].co = inv @ w
    head.data.update()

sculpt_basis(dhead)

# --- grooms: template-space cards warped onto David's head ---
GR = os.path.join(ROOT, "grooms")
HAIR = os.environ.get("TWIN_HAIR", "Hair_S_BrushCut")
GROOMS = [(HAIR, Vector((0, 0, 0 if "BrushCut" in HAIR else -0.11))), ("Eyebrows_M_Natural", Vector((0, 0, 0)))]
HAIR_RGB = (0.007, 0.006, 0.006)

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
    am.inputs[1].default_value = 1.6 if "Eyebrows" in name else 1.0
    nt.links.new(sep.outputs[0], am.inputs[0]); nt.links.new(am.outputs[0], bsdf.inputs["Alpha"])
    ramp = nt.nodes.new("ShaderNodeMix"); ramp.data_type = 'RGBA'
    ramp.inputs[6].default_value = ((0.012, 0.009, 0.007, 1) if "Eyebrows" in name else (*HAIR_RGB, 1))
    ramp.inputs[7].default_value = (HAIR_RGB[0] * 1.8, HAIR_RGB[1] * 1.8, HAIR_RGB[2] * 1.8, 1)
    nt.links.new(sep.outputs[1], ramp.inputs[0]); nt.links.new(ramp.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    if hasattr(m, "surface_render_method"): m.surface_render_method = 'DITHERED'
    o.data.materials.clear(); o.data.materials.append(m)
    if arm and "head" in arm.data.bones:
        w = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = "head"; o.matrix_world = w
bpy.data.objects.remove(tmpl)

# --- Likeness edits on brows and hair ---
hbvh = BVHTree.FromPolygons(dst, [tuple(p.vertices) for p in dhead.data.polygons if dhead.data.materials[p.material_index].name.lower().find('head') >= 0])
def surf(p):
    loc, nrm, _, d = hbvh.find_nearest(p); s = 1 if (p - loc).dot(nrm) >= 0 else -1
    return loc, nrm, s * d

def edit_brows(o, lift=0.0038, arch=0.0018, thin=0.85):
    mw = o.matrix_world; inv = mw.inverted(); vs = o.data.vertices
    wp = [mw @ v.co for v in vs]
    for side in (1, -1):
        idx = [i for i, p in enumerate(wp) if p.x * side > 0]
        xs = [abs(wp[i].x) for i in idx]; x0, x1 = min(xs), max(xs)
        z_mean = sum(wp[i].z for i in idx) / len(idx)
        for i in idx:
            p = wp[i].copy(); _, _, off = surf(p)
            t = (abs(p.x) - x0) / (x1 - x0 + 1e-9)
            arch_dz = arch * math.sin(math.pi * min(1.0, t))
            p.z = z_mean + (p.z - z_mean) * thin + lift + arch_dz
            loc, nrm, _ = surf(p); p = loc + nrm * max(0.0005, off)
            vs[i].co = inv @ p
    o.data.update()

def edit_hair(o, side_keep=1.0, top_lift=3.3):
    mw = o.matrix_world; inv = mw.inverted()
    top = max((mw @ v.co).z for v in o.data.vertices)
    for v in o.data.vertices:
        p = mw @ v.co; loc, nrm, off = surf(p)
        if off <= 0: continue
        if p.y < -0.02 and p.z > 1.65:
            front_w = max(0.0, min(1.0, (-0.02 - p.y) / 0.08))
            center_w = math.exp(-(p.x / 0.052) ** 2)
            p_shifted = p + Vector((0, 0, 0.016 * front_w * center_w))
            loc, nrm, _ = surf(p_shifted)
        side = max(0.0, min(1.0, (abs(nrm.x) - 0.45) / 0.4)) * max(0.0, min(1.0, (top - 0.06 - p.z) / 0.04))
        up = max(0.0, nrm.z)
        k = (1 - side) * 1.0 + side * side_keep
        k *= 1 + (top_lift - 1) * up
        new_p = loc + nrm * off * k + Vector((0, 0, 0.004 * up * (top_lift - 1) / 0.25))
        v.co = inv @ new_p
    o.data.update()

def densify_sides(o, top_drop=0.05, copies=((0.0015, 0, 0.002), (-0.0015, 0, -0.002))):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; inv = mw.inverted().to_3x3()
    top = max((mw @ v.co).z for v in bm.verts)
    side = [f for f in bm.faces if (lambda c: abs(c.x) > 0.045 and c.z < top - top_drop)(mw @ f.calc_center_median())]
    for d in copies:
        r = bmesh.ops.duplicate(bm, geom=side)
        bmesh.ops.translate(bm, verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)], vec=inv @ Vector(d))
    bm.to_mesh(o.data); bm.free(); o.data.update()

for o in bpy.data.objects:
    if o.name.startswith("Eyebrows"): edit_brows(o); print("EDIT brows")
    if o.name.startswith("Hair_"): edit_hair(o); densify_sides(o); print("EDIT hair")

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
sc.cycles.samples = 96
sc.cycles.transparent_max_bounces = 128
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.06, 0.065, 0.07, 1)

def light(name, loc, energy, size):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 1.6)) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
light("Key", (0.7, -1.3, 1.95), 100, 1.1)
light("Fill", (-1.1, -1.0, 1.6), 42, 1.5)
light("Rim", (0.0, 1.2, 2.0), 65, 0.8)

cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85

def shot(tag, ang):
    a = math.radians(ang); d = 1.15
    cam.location = Vector((d * math.sin(a), -d * math.cos(a), 1.6))
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = os.path.join(ROOT, f"preview_{TAG}{tag}.png")
    bpy.ops.render.render(write_still=True)

shot("front", 0); shot("threeq", 35)
for im in list(bpy.data.images):
    if im.source == 'FILE' and not (im.filepath and os.path.isfile(bpy.path.abspath(im.filepath))):
        bpy.data.images.remove(im)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
