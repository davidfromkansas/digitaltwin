"""Own saved copy of the MetaHuman skin shader for the fit54u review head: /Game/Twin6Groom/MI_DavidSkinMH, a material instance of the same parent as the preset preview's head material, with every parameter copied,
the preset's generated textures (normal, cavity, animated wrinkle deltas) saved as our own copies under /Game/Twin6Groom/MHSkin, and David's colour map (args "base", an asset path) as Basecolor. Assigned to the head slot as a component override.
args scripts/_skin_own.json {"base": "/Game/Twin6Groom/T_DavidSkin", "assign": true} -> export/take6_groom/mh_skin_own.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_skin_own.json")); eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; at = unreal.AssetToolsHelpers.get_asset_tools(); D = "/Game/Twin6Groom"
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); h = next(x for x in acts if x.get_actor_label() == "GroomHead").skeletal_mesh_component; i = [str(s) for s in h.get_material_slot_names()].index("head_shader_shader")
    P = f"{D}/MI_DavidSkinMH"
    if not eal.does_asset_exist(P) or A.get("rebuild"):
        p = next(x for x in acts if x.get_actor_label() == "PresetMH"); f = next(c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Face")
        m = f.get_material([str(s) for s in f.get_material_slot_names()].index("head_shader_shader")); par = m.get_editor_property("parent"); out["parent"] = par.get_path_name(); base = m.get_base_material()
        mi = unreal.load_asset(P) if eal.does_asset_exist(P) else at.create_asset("MI_DavidSkinMH", D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(mi, par)
        for n in mel.get_scalar_parameter_names(base): mel.set_material_instance_scalar_parameter_value(mi, n, m.get_scalar_parameter_value(n))
        for n in mel.get_vector_parameter_names(base): mel.set_material_instance_vector_parameter_value(mi, n, m.get_vector_parameter_value(n))
        out["saved_tex"] = {}
        for n in mel.get_texture_parameter_names(base):
            t = m.get_texture_parameter_value(n)
            if not t: continue
            if t.get_path_name().startswith("/Engine/Transient"):
                tp = f"{D}/MHSkin/T_MH_" + str(n).replace(" ", "_"); c = unreal.load_asset(tp) if eal.does_asset_exist(tp) else eal.duplicate_loaded_asset(t, tp); out["saved_tex"][str(n)] = c.get_path_name() if c else None
                if c: eal.save_asset(tp); t = c
                else: continue
            mel.set_material_instance_texture_parameter_value(mi, n, t)
        try: out["static"] = [str(x) for x in mel.get_static_switch_parameter_names(base)][:80]
        except Exception as e: out["static_err"] = repr(e)
        mel.update_material_instance(mi); eal.save_asset(P)
    mi = unreal.load_asset(P)
    if A.get("base"): mel.set_material_instance_texture_parameter_value(mi, "Basecolor", unreal.load_asset(A["base"])); mel.update_material_instance(mi); eal.save_asset(P)
    for k, (fn, comp) in (A.get("tex") or {}).items():      # saved textures from files: {"Normal": ["l4_skin/MH_Normal.png", "TC_NORMALMAP"]}
        nm = "T_MH_" + k.replace(" ", "_"); t = unreal.AssetImportTask(); t.filename = f"{R}/{fn}"; t.destination_path = D + "/MHSkin"; t.destination_name = nm; t.replace_existing = True; t.automated = True; t.save = True; at.import_asset_tasks([t]); T = unreal.load_asset(f"{D}/MHSkin/{nm}")
        T.set_editor_property("srgb", False); T.set_editor_property("compression_settings", getattr(unreal.TextureCompressionSettings, comp)); eal.save_asset(f"{D}/MHSkin/{nm}"); mel.set_material_instance_texture_parameter_value(mi, k, T)
    for k, v in (A.get("scalar") or {}).items(): mel.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (A.get("vector") or {}).items(): mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
    mel.update_material_instance(mi); eal.save_asset(P)
    if A.get("assign", True): h.set_material(i, mi)
    out["mi"] = P; out["scalars"] = {str(n): mel.get_material_instance_scalar_parameter_value(mi, n) for n in mel.get_scalar_parameter_names(mi.get_base_material())}
    out["vectors"] = {str(n): str(mel.get_material_instance_vector_parameter_value(mi, n)) for n in mel.get_vector_parameter_names(mi.get_base_material())}
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_skin_own.json", "w"), indent=1)
