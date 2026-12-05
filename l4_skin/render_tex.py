"""Blender: render the fit54 head with a skin base-colour texture through capture cameras. args: fbx views.json texture outdir. env EYE_TEX = eye colour map (else flat placeholder), RES = resolution multiplier"""
import bpy, sys, json, os, numpy as np
from mathutils import Matrix
fbx, vj, tex, out = sys.argv[-4:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]; img = bpy.data.images.load(tex)
if os.environ.get("LASH_V"):       # edited lash-card positions (l3_eyes/make_lashes.py), world space
    if head.data.shape_keys: head.shape_key_clear()
    lv = np.load(os.environ["LASH_V"]); Mi = np.linalg.inv(np.array(head.matrix_world)); pl = lv["pos"] @ Mi[:3, :3].T + Mi[:3, 3]
    for i_, p_ in zip(lv["idx"], pl): head.data.vertices[int(i_)].co = p_
if os.environ.get("LASH_BAND"):     # strand ribbons (l3_eyes/make_lash_band.py lashes, l5_groom/brows.py brows; paths separated by ","), world space, each its own object, one dark hair material
    mb = bpy.data.materials.new("StrandMat"); mb.use_nodes = True; pb = mb.node_tree.nodes["Principled BSDF"]; pb.inputs["Base Color"].default_value = (0.012, 0.009, 0.007, 1); pb.inputs["Roughness"].default_value = 1.0; pb.inputs["Specular IOR Level"].default_value = 0.0
    mh = bpy.data.materials.new("HairMat"); mh.use_nodes = True; ph = mh.node_tree.nodes["Principled BSDF"]; ph.inputs["Base Color"].default_value = (0.010, 0.008, 0.007, 1); ph.inputs["Roughness"].default_value = 0.8; ph.inputs["Specular IOR Level"].default_value = 0.1; at_ = mh.node_tree.nodes.new("ShaderNodeAttribute"); at_.attribute_name = "hc"; mx_ = mh.node_tree.nodes.new("ShaderNodeMixRGB"); mx_.inputs[1].default_value = (0.006, 0.005, 0.005, 1); mx_.inputs[2].default_value = (0.060, 0.048, 0.040, 1); mh.node_tree.links.new(at_.outputs["Fac"], mx_.inputs[0]); mh.node_tree.links.new(mx_.outputs[0], ph.inputs["Base Color"])     # head hair: soft sheen
    for pth in os.environ["LASH_BAND"].split(","):
        lb = np.load(pth); nm_ = os.path.splitext(os.path.basename(pth))[0];
        if "STR" in lb.files:      # strand groom (l5_groom/groom.py): real hair curves, physical hair shader
            st_ = lb["STR"]; cv_ = bpy.data.hair_curves.new(nm_); cv_.add_curves([st_.shape[1]] * st_.shape[0]); cv_.attributes["position"].data.foreach_set("vector", st_.reshape(-1).astype(float).tolist())
            ra_ = cv_.attributes.get("radius") or cv_.attributes.new("radius", "FLOAT", "POINT"); tp_ = np.linspace(1, 0.25, st_.shape[1])[None] * lb["RAD"][:, None] * float(os.environ.get("STRAND_W", 1.0)); ra_.data.foreach_set("value", tp_.reshape(-1).astype(float).tolist())
            mg_ = bpy.data.materials.new("HairStrandMat"); mg_.use_nodes = True; ntg_ = mg_.node_tree; hb_ = ntg_.nodes.new("ShaderNodeBsdfHairPrincipled"); hb_.parametrization = "MELANIN"; hb_.inputs["Melanin"].default_value = float(os.environ.get("MELANIN", 0.92)); hb_.inputs["Melanin Redness"].default_value = 0.35; hb_.inputs["Roughness"].default_value = float(os.environ.get("HAIR_ROUGH", 0.2)); hb_.inputs["Radial Roughness"].default_value = 0.3; hb_.inputs["Random Roughness"].default_value = 0.2; hb_.inputs["Random Color"].default_value = 0.15
            if "SHORT" in lb.files:      # clipped hair is cut across the shaft and bristles: rougher, no combed sheen
                sa_ = cv_.attributes.new("short", "FLOAT", "CURVE"); sa_.data.foreach_set("value", lb["SHORT"].astype(float).tolist()); at_ = ntg_.nodes.new("ShaderNodeAttribute"); at_.attribute_name = "short"; mr_ = ntg_.nodes.new("ShaderNodeMath"); mr_.operation = "MULTIPLY_ADD"; mr_.inputs[1].default_value = 0.6; mr_.inputs[2].default_value = hb_.inputs["Roughness"].default_value; ntg_.links.new(at_.outputs["Fac"], mr_.inputs[0]); ntg_.links.new(mr_.outputs[0], hb_.inputs["Roughness"]); ntg_.links.new(mr_.outputs[0], hb_.inputs["Radial Roughness"])
            ntg_.links.new(hb_.outputs[0], ntg_.nodes["Material Output"].inputs["Surface"]); cv_.materials.append(mg_); og_ = bpy.data.objects.new(nm_, cv_); bpy.context.scene.collection.objects.link(og_); bpy.context.scene.cycles_curves.subdivisions = 3; continue
        me_ = bpy.data.meshes.new(nm_); me_.from_pydata(lb["V"].tolist(), [], lb["F"].tolist()); me_.update(); ob_ = bpy.data.objects.new(nm_, me_); bpy.context.scene.collection.objects.link(ob_); me_.materials.append(mb if not nm_.startswith("hair") else mh)
        if "UV0" in lb.files:      # hair cards (l5_groom/cards.py): two UV sets, atlas + per-card occlusion map, bent normals, double-sided alpha material
            for un_ in ("UV0", "UV1"): ul_ = me_.uv_layers.new(name=un_.lower()); ul_.data.foreach_set("uv", lb[un_][[v_ for p_ in me_.polygons for v_ in p_.vertices]].ravel().tolist())
            me_.polygons.foreach_set("use_smooth", [True] * len(me_.polygons)); me_.normals_split_custom_set_from_vertices(lb["N"].tolist())
            mc_ = bpy.data.materials.new("HairCardMat"); mc_.use_nodes = True; mc_.use_backface_culling = False; nt_ = mc_.node_tree; pc_ = nt_.nodes["Principled BSDF"]; L_ = nt_.links.new
            u0_ = nt_.nodes.new("ShaderNodeUVMap"); u0_.uv_map = "uv0"; u1_ = nt_.nodes.new("ShaderNodeUVMap"); u1_.uv_map = "uv1"
            ta_ = nt_.nodes.new("ShaderNodeTexImage"); ta_.image = bpy.data.images.load(str(lb["TEX"][0])); ta_.image.colorspace_settings.name = "Non-Color"; ta_.image.alpha_mode = "CHANNEL_PACKED"; ta_.extension = "EXTEND"; L_(u0_.outputs[0], ta_.inputs[0])
            to_ = nt_.nodes.new("ShaderNodeTexImage"); to_.image = bpy.data.images.load(str(lb["TEX"][1])); to_.image.colorspace_settings.name = "Non-Color"; L_(u1_.outputs[0], to_.inputs[0])
            sp_ = nt_.nodes.new("ShaderNodeSeparateColor"); L_(ta_.outputs["Color"], sp_.inputs[0])
            m1_ = nt_.nodes.new("ShaderNodeMath"); m1_.operation = "MULTIPLY_ADD"; m1_.inputs[1].default_value = 0.6; m1_.inputs[2].default_value = 0.4; L_(sp_.outputs[1], m1_.inputs[0])      # root-to-tip: 0.25 at the root, 1 at the tip
            m2_ = nt_.nodes.new("ShaderNodeMath"); m2_.operation = "MULTIPLY"; L_(sp_.outputs[0], m2_.inputs[0]); L_(m1_.outputs[0], m2_.inputs[1])
            m3_ = nt_.nodes.new("ShaderNodeMath"); m3_.operation = "MULTIPLY"; L_(m2_.outputs[0], m3_.inputs[0]); L_(to_.outputs["Color"], m3_.inputs[1])
            mx2_ = nt_.nodes.new("ShaderNodeMixRGB"); mx2_.inputs[1].default_value = (0.006, 0.005, 0.005, 1); mx2_.inputs[2].default_value = (0.045, 0.036, 0.030, 1); L_(m3_.outputs[0], mx2_.inputs[0]); L_(mx2_.outputs[0], pc_.inputs["Base Color"]); L_(ta_.outputs["Alpha"], pc_.inputs["Alpha"])
            an_ = float(os.environ.get("CARD_ANISO", 0))
            if an_: tg_ = nt_.nodes.new("ShaderNodeTangent"); tg_.direction_type = "UV_MAP"; tg_.uv_map = "uv0"; L_(tg_.outputs[0], pc_.inputs["Tangent"])
            pc_.inputs["Roughness"].default_value = float(os.environ.get("CARD_ROUGH", 0.45)); pc_.inputs["Specular IOR Level"].default_value = float(os.environ.get("CARD_SPEC", 0.45)); pc_.inputs["Anisotropic"].default_value = an_; pc_.inputs["Anisotropic Rotation"].default_value = 0.25
            me_.materials.clear(); me_.materials.append(mc_)
        if "C" in lb.files: at2_ = me_.attributes.new("hc", "FLOAT", "POINT"); at2_.data.foreach_set("value", lb["C"].astype(float).tolist())
        if nm_.startswith("hair_"): me_.polygons.foreach_set("use_smooth", [True] * len(me_.polygons))     # sculpted hair (block-out, locks): smooth shaded
if os.environ.get("EYE_AO"):
    # lid shadow on the eyeballs by ambient occlusion from the head itself. The hidden shells in front of the eyes (slots 5, 7, 8) would count as occluders, so they are removed;
    # the lash cards (slot 6) go to their own object for the same reason
    if head.data.shape_keys: head.shape_key_clear()
    bpy.context.view_layer.objects.active = head; head.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
    for q in (5, 7, 8): head.active_material_index = q; bpy.ops.object.material_slot_select()
    bpy.ops.mesh.delete(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); head.active_material_index = 6; bpy.ops.object.material_slot_select(); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
for i, m in enumerate(head.data.materials):
    if not m: continue
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); nm = m.name.lower()
    if i == 6 and os.environ.get("LASH_TEX"):     # lash cards: dark hair where the map's alpha is set, see-through elsewhere
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.environ["LASH_TEX"]); s = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        d = nt.nodes.new("ShaderNodeBsdfPrincipled"); d.inputs["Base Color"].default_value = (0.012, 0.009, 0.008, 1); d.inputs["Roughness"].default_value = 0.8; d.inputs["Specular IOR Level"].default_value = 0.05
        nt.links.new(t.outputs["Alpha"], s.inputs[0]); nt.links.new(tr.outputs[0], s.inputs[1]); nt.links.new(d.outputs[0], s.inputs[2])
    elif i == 5 and os.environ.get("EYE_OCC"):
        # occlusion shell in front of each eyeball (v = 0 at the lower lid edge, 1 at the upper, u across): the lids' shadow on the eye, as Unreal's eye-occlusion material does.
        # EYE_OCC = "upper_width,upper_strength,lower_width,lower_strength,corner_width,corner_strength"; it darkens what is behind it by that factor
        uw, us, lw, ls, cw, cs_ = [float(x) for x in os.environ["EYE_OCC"].split(",")]; s = nt.nodes.new("ShaderNodeBsdfTransparent"); uvn = nt.nodes.new("ShaderNodeUVMap"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uvn.outputs[0], sp.inputs[0])
        def mth(op, a_, b_=None, clamp=False):
            n_ = nt.nodes.new("ShaderNodeMath"); n_.operation = op; n_.use_clamp = clamp
            for q, v_ in enumerate((a_, b_)):
                if v_ is None: continue
                if isinstance(v_, (int, float)): n_.inputs[q].default_value = v_
                else: nt.links.new(v_, n_.inputs[q])
            return n_.outputs[0]
        up = mth('MULTIPLY', mth('POWER', mth('DIVIDE', mth('SUBTRACT', sp.outputs[1], 1 - uw), uw, True), 1.5), us)
        lo = mth('MULTIPLY', mth('DIVIDE', mth('SUBTRACT', lw, sp.outputs[1]), lw, True), ls)
        co = mth('MULTIPLY', mth('DIVIDE', mth('SUBTRACT', cw, mth('MINIMUM', sp.outputs[0], mth('SUBTRACT', 1.0, sp.outputs[0]))), cw, True), cs_)
        al = mth('SUBTRACT', 1.0, mth('MAXIMUM', mth('MAXIMUM', up, lo), co), True); rgb = nt.nodes.new("ShaderNodeCombineColor")
        for q in range(3): nt.links.new(al, rgb.inputs[q])
        nt.links.new(rgb.outputs[0], s.inputs[0])
    elif "hide" in nm or "lash" in nm: s = nt.nodes.new("ShaderNodeBsdfTransparent")
    else:
        s = nt.nodes.new("ShaderNodeBsdfPrincipled"); s.inputs["Roughness"].default_value = 0.55
        if i == 0:
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.links.new(t.outputs[0], s.inputs["Base Color"])
            s.inputs["Subsurface Weight"].default_value = 0.15; s.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2); s.inputs["Subsurface Scale"].default_value = 0.004
        elif "eye" in nm and os.environ.get("EYE_TEX"):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.environ["EYE_TEX"]); nt.links.new(t.outputs[0], s.inputs["Base Color"])
            if os.environ.get("EYE_AO"):      # EYE_AO = "distance_mm,power": base colour is multiplied by occlusion ** power
                dm, pw = [float(x) for x in os.environ["EYE_AO"].split(",")]; ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = dm / 1000; ao.only_local = True; ao.samples = 32
                p_ = nt.nodes.new("ShaderNodeMath"); p_.operation = 'POWER'; nt.links.new(ao.outputs["AO"], p_.inputs[0]); p_.inputs[1].default_value = pw; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(p_.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], s.inputs["Base Color"])
                sm = nt.nodes.new("ShaderNodeMath"); sm.operation = 'MULTIPLY'; nt.links.new(p_.outputs[0], sm.inputs[0]); sm.inputs[1].default_value = float(os.environ.get("EYE_SPEC", 0.6)); nt.links.new(sm.outputs[0], s.inputs["Specular IOR Level"])
            s.inputs["Roughness"].default_value = 0.08; s.inputs["Specular IOR Level"].default_value = 0.6     # wet surface; the mesh has no separate cornea
        else: s.inputs["Base Color"].default_value = (0.04, 0.02, 0.01, 1) if "eye" in nm else (0.6, 0.55, 0.5, 1)
    nt.links.new(s.outputs[0], o.inputs[0])
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.view_settings.view_transform = 'Standard'; sc.cycles.device = 'GPU'; sc.cycles.transparent_max_bounces = 64   # hidden lash/eye-shell layers stack up; at the default 8 they render black
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'CUDA'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
W, H = 720, 1280; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = True; sc.render.resolution_percentage = int(100 * float(os.environ.get('RES', 1)))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
# LOOK=<view key>: both eyeballs are turned to look at that view's camera position in every view. In the capture he looks at the phone ~26 cm ahead in the frontal frames (eyes converge ~7 deg each)
# and keeps roughly that gaze relative to the head as he turns
me = head.data; mw = np.array(head.matrix_world); eyes = []
if os.environ.get('LOOK') and me.shape_keys: head.shape_key_clear()     # with shape keys present, edits to the vertices are ignored
VJ = json.load(open(vj)); tgt = np.array(VJ[os.environ['LOOK']]['t']) if os.environ.get('LOOK') else None
GZ = json.load(open(os.environ['GAZE'])) if os.environ.get('GAZE') else None     # per-view fitted gaze directions (l3_eyes/fit_gaze.py); overrides the LOOK target
if os.environ.get("LOOK"):
    for mi_, m in enumerate(me.materials):
        if m and "eye" in m.name.lower():
            vi = sorted({v for p in me.polygons if p.material_index == mi_ for v in p.vertices})
            if not vi: continue
            P0 = np.array([me.vertices[i].co for i in vi]); Pw = P0 @ mw[:3, :3].T + mw[:3, 3]
            A_ = np.c_[2 * Pw, np.ones(len(Pw))]; s_ = np.linalg.lstsq(A_, (Pw ** 2).sum(1), rcond=None)[0]; uvl = me.uv_layers[0].data
            li = [l for p in me.polygons if p.material_index == mi_ for l in p.loop_indices]; l0 = min(li, key=lambda l: (uvl[l].uv[0] - .5) ** 2 + (uvl[l].uv[1] - .5) ** 2)
            pole = np.array(me.vertices[me.loops[l0].vertex_index].co) @ mw[:3, :3].T + mw[:3, 3]; eyes.append((vi, Pw, s_[:3], (pole - s_[:3]) / np.linalg.norm(pole - s_[:3])))
def look(t, gz=None):
    Mi = np.linalg.inv(mw)
    for vi, Pw, c_, f in eyes:
        g_ = np.array(gz['pos' if c_[0] > 0 else 'neg']) if gz else (t - c_) / np.linalg.norm(t - c_); ax = np.cross(f, g_); s = np.linalg.norm(ax); cth = f @ g_
        if s < 1e-8: Rm = np.eye(3)
        else: ax /= s; Kx = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Rm = np.eye(3) + s * Kx + (1 - cth) * Kx @ Kx
        Pn = (Pw - c_) @ Rm.T + c_; Pl = Pn @ Mi[:3, :3].T + Mi[:3, 3]
        for i, p in zip(vi, Pl): me.vertices[i].co = p
    me.update()
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
ld = bpy.data.lights.new("l", 'AREA'); ld.energy = float(os.environ.get("LIGHT", 6)); ld.size = 0.4; ld.shape = "DISK"; lt = bpy.data.objects.new("l", ld); sc.collection.objects.link(lt)
if os.environ.get("SAVE_BLEND"):     # save the assembled scene (rig + skin + eyes + strand grooms) instead of rendering; grooms follow the head bone
    arm_ = next(o for o in bpy.data.objects if o.type == "ARMATURE"); hb_n = next(b.name for b in arm_.data.bones if b.name.lower() == "head"); rep_ = {"armature": arm_.name, "bone": hb_n, "grooms": {}}
    for o in [o for o in bpy.data.objects if o.type == "CURVES" or (o.type == "MESH" and o.parent is None and not any(m.type == "ARMATURE" for m in o.modifiers))]:      # strand grooms and the lash strips
        mw_ = o.matrix_world.copy(); o.parent = arm_; o.parent_type = "BONE"; o.parent_bone = hb_n; bpy.context.view_layer.update(); o.matrix_world = mw_; rep_["grooms"][o.name] = len(o.data.curves) if o.type == "CURVES" else len(o.data.vertices)
    bpy.context.view_layer.update(); rep_["world_shift_m"] = max(float((o.matrix_world.translation).length) for o in bpy.data.objects if o.type == "CURVES")
    rep_["meshes"] = {o.name: [len(o.data.vertices), len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0] for o in bpy.data.objects if o.type == "MESH"}; rep_["bones"] = len(arm_.data.bones)
    rep_["packed"] = []
    for im_ in list(bpy.data.images):
        if im_.filepath and os.path.isfile(bpy.path.abspath(im_.filepath)): im_.pack(); rep_["packed"].append(im_.name)
        elif im_.source == "FILE" and not im_.packed_file: bpy.data.images.remove(im_)      # placeholder textures the FBX names but does not carry
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE_BLEND"]); json.dump(rep_, open(os.environ["SAVE_BLEND"] + ".json", "w"), indent=1); print("SAVED", rep_); sys.exit(0)

for k, v in json.load(open(vj)).items():
    R = np.array(v["R"]); t = np.array(v["t"]); fx, fy, cx, cy = v["K"]
    M = np.eye(4); M[:3, :3] = R @ np.diag([1, -1, -1]); M[:3, 3] = t
    if tgt is not None: look(tgt, GZ.get(k) if GZ else None)
    cam.matrix_world = Matrix(M.tolist()); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = fx / W * 36
    cd.shift_x = -(cx - W / 2) / W; cd.shift_y = (cy - H / 2) / W; cd.clip_start = 0.01
    M2 = M.copy(); M2[:3, 3] = t + M[:3, :3] @ np.array([0.0, 0.25, 0.05]); lt.matrix_world = Matrix(M2.tolist())
    sc.render.filepath = os.path.join(out, f"view_{k}.png"); bpy.ops.render.render(write_still=True)
