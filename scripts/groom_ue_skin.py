"""Put David's skin and eye colour textures on the head actor in the open level (component overrides only; the fit54t asset itself is not changed). Run through run_in_editor.py after groom_ue_scene.py setup."""
import unreal, json, os
EYE_FILL = 0.07; TEAR_OP = 0.04; LASH_CLIP = 0.45      # lash alpha cut on the fine lash map (lash_tex_ue.py). Dithered masking drew each lash card as a stippled rectangle, so the cut is hard
SSS_MFP = 0.35      # cm: how far light travels under the skin; the profile default bleeds orange-red around the ears, nose and jaw
SSS_COL = (1.0, 0.55, 0.42)      # scatter colour: the default travels almost only in red, which draws a red line at every shadow edge (nostrils, lid edge, hairline)
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; at = unreal.AssetToolsHelpers.get_asset_tools(); D = "/Game/Twin6Groom"
    def tex(src, name):
        t = unreal.AssetImportTask(); t.filename = src; t.destination_path = D; t.destination_name = name; t.replace_existing = True; t.automated = True; t.save = True; at.import_asset_tasks([t]); return unreal.load_asset(f"{D}/{name}")
    def mat(name, T, rough, spec, sss=False, emis=0, RM=None):
        P = f"{D}/{name}"; m = unreal.load_asset(P) if eal.does_asset_exist(P) else at.create_asset(name, D, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m)
        if sss:      # skin: light scatters under the surface (Unreal's subsurface profile, default profile is tuned for skin), so it does not read as painted plastic
            try:
                PP = f"{D}/SP_DavidSkin"; sp = unreal.load_asset(PP) if eal.does_asset_exist(PP) else at.create_asset("SP_DavidSkin", D, unreal.SubsurfaceProfile, unreal.SubsurfaceProfileFactory()); st_ = sp.get_editor_property("settings"); out["sp_before"] = {k: str(st_.get_editor_property(k)) for k in ("mean_free_path_distance", "world_unit_scale", "mean_free_path_color", "surface_albedo")}
                st_.set_editor_property("mean_free_path_distance", SSS_MFP); st_.set_editor_property("mean_free_path_color", unreal.LinearColor(*SSS_COL, 1.0)); sp.set_editor_property("settings", st_); eal.save_asset(PP)
                m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SUBSURFACE_PROFILE); m.set_editor_property("subsurface_profile", sp); out["sss"] = PP
                o_ = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 400); o_.set_editor_property("r", 1.0); mel.connect_material_property(o_, "", unreal.MaterialProperty.MP_OPACITY)
            except Exception as e: out["sss_err"] = repr(e)
        s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -500, 0); s.set_editor_property("texture", T); mel.connect_material_property(s, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
        if RM is not None:      # surface map: R roughness, G specular, B scatter amount (l3_eyes/skin_rough.py)
            r_ = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -500, 200); r_.set_editor_property("texture", RM); r_.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
            mel.connect_material_property(r_, "R", unreal.MaterialProperty.MP_ROUGHNESS); mel.connect_material_property(r_, "G", unreal.MaterialProperty.MP_SPECULAR)
            if sss: mel.connect_material_property(r_, "B", unreal.MaterialProperty.MP_OPACITY)
        else:
            for v, y, p in ((rough, 200, unreal.MaterialProperty.MP_ROUGHNESS), (spec, 300, unreal.MaterialProperty.MP_SPECULAR)):
                e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, y); e.set_editor_property("r", v); mel.connect_material_property(e, "", p)
        if emis:      # eyes sit in the shade of the lids under any top light; a small self-lit share keeps the whites from going grey (the usual game eye-fill trick)
            k_ = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 500); k_.set_editor_property("r", emis); mu_ = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 500); mel.connect_material_expressions(s, "RGB", mu_, "A"); mel.connect_material_expressions(k_, "", mu_, "B"); mel.connect_material_property(mu_, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.recompile_material(m); eal.save_asset(P); return m
    RMt = None
    if os.path.exists(f"{R}/l5_groom/skin_rough.png"):
        RMt = tex(f"{R}/l5_groom/skin_rough.png", "T_DavidSkinRough"); RMt.set_editor_property("srgb", False); RMt.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS); eal.save_asset(f"{D}/T_DavidSkinRough")
    ms = mat("M_DavidSkin", tex(f"{R}/l5_groom/skin_groom.png", "T_DavidSkin"), 0.56, 0.3, True, 0, RMt); me = mat("M_DavidEye", tex(f"{R}/l3_eyes/David_Eyes_UE.png", "T_DavidEye"), 0.22, 0.5, False, EYE_FILL)
    mth = mat("M_DavidTeeth", tex(f"{R}/l3_mouth/David_Teeth.png", "T_DavidTeeth"), 0.28, 0.5)      # teeth, gums, tongue and mouth lining: painted from the mesh by l3_mouth/teeth_tex.py
    tl = tex(f"{R}/l3_eyes/David_Eyelashes_UE.png", "T_DavidLash"); P = f"{D}/M_DavidLash"; ml = unreal.load_asset(P) if eal.does_asset_exist(P) else at.create_asset("M_DavidLash", D, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(ml)
    ml.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); ml.set_editor_property("two_sided", True)      # translucent: soft lash edges. A hard alpha cut gave inked or broken strokes, a dithered cut gave stipple
    ml.set_editor_property("opacity_mask_clip_value", LASH_CLIP); ml.set_editor_property("dither_opacity_mask", False); s = mel.create_material_expression(ml, unreal.MaterialExpressionTextureSample, -500, 0); s.set_editor_property("texture", tl)
    mel.connect_material_property(s, "A", unreal.MaterialProperty.MP_OPACITY); e = mel.create_material_expression(ml, unreal.MaterialExpressionConstant3Vector, -500, 300); e.set_editor_property("constant", unreal.LinearColor(0.012, 0.008, 0.006, 1)); mel.connect_material_property(e, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for v, y, p in ((1.0, 500, unreal.MaterialProperty.MP_ROUGHNESS), (0.0, 600, unreal.MaterialProperty.MP_SPECULAR)):      # matte: default gloss put white glints on the lashes
        k = mel.create_material_expression(ml, unreal.MaterialExpressionConstant, -500, y); k.set_editor_property("r", v); mel.connect_material_property(k, "", p)
    mel.recompile_material(ml); eal.save_asset(P)
    P = f"{D}/M_DavidTear"; mt = unreal.load_asset(P) if eal.does_asset_exist(P) else at.create_asset("M_DavidTear", D, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(mt)      # tear line: the thin wet strip where lid meets eye (the head's own eyeEdge mesh), clear and glossy
    mt.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); mt.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    e = mel.create_material_expression(mt, unreal.MaterialExpressionConstant3Vector, -500, 0); e.set_editor_property("constant", unreal.LinearColor(0.5, 0.26, 0.22, 1)); mel.connect_material_property(e, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for v, y, p in ((0.2, 200, unreal.MaterialProperty.MP_ROUGHNESS), (0.06, 300, unreal.MaterialProperty.MP_SPECULAR), (TEAR_OP, 400, unreal.MaterialProperty.MP_OPACITY)):
        e = mel.create_material_expression(mt, unreal.MaterialExpressionConstant, -500, y); e.set_editor_property("r", v); mel.connect_material_property(e, "", p)
    mel.recompile_material(mt); eal.save_asset(P)
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == "GroomHead":
            c = a.skeletal_mesh_component; names = [str(n) for n in c.get_material_slot_names()]; out["slots"] = names
            for i, n in enumerate(names):
                if n.startswith("head"): c.set_material(i, ms)
                elif n.startswith("eyelashes"): c.set_material(i, ml)
                elif n.startswith("eyeEdge"): c.set_material(i, mt)
                elif n.startswith("teeth"): c.set_material(i, mth)
                elif n.startswith("eyeLeft") or n.startswith("eyeRight"): c.set_material(i, me)
            out["set"] = True
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_skin.json", "w"))
