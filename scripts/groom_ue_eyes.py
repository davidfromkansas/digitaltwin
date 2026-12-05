"""Layered eye system on the head actor in the open level (component overrides; the fit54t asset is not changed).
Foundation: the MetaHuman eye shaders in the MetaHumanCharacter plugin; David's look is set as parameters on our own instances in /Game/Twin6Groom:
 eyeball (refractive cornea, recessed iris, sclera with veins and limbus) -> eyeLeft / eyeRight; lid shadow -> eyeshell; tear line -> eyeEdge; lashes -> eyelashes.
Parameters: scripts/eye_params.json {layer: {scalar: {}, vector: {}, switch: {}}}; lash null = our own M_DavidLash; {"off": true} hides a layer (used by gates/eye_layer_gates.py). Run after groom_ue_skin.py."""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    P = json.load(open(f"{R}/scripts/eye_params.json")); eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC = dict(eyeL="/MetaHumanCharacter/Materials/MI_Eye_Left_MHC", eyeR="/MetaHumanCharacter/Materials/MI_Eye_Right_MHC", shadow="/MetaHumanCharacter/Lookdev_UHM/Eye/Materials/MI_eye_occlusion_unified", tear="/MetaHumanCharacter/Lookdev_UHM/Eye/Materials/MI_eye_lacrimal_fluid_unified", lash="/MetaHumanCharacter/Materials/MI_Eyelashes_HigherLODs")
    def inst(key):
        cfg = P.get("eye" if key in ("eyeL", "eyeR") else key)
        if cfg is None: return unreal.load_asset("/Game/Twin6Groom/M_DavidLash") if key == "lash" else None
        if cfg.get("off") or cfg.get("groom"): return unreal.load_asset("/MetaHumanCharacter/Materials/M_Hide")      # layer switched off, for the per-layer on/off check
        p = f"/Game/Twin6Groom/MI_David_{key}"
        m = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(f"MI_David_{key}", "/Game/Twin6Groom", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.clear_all_material_instance_parameters(m); mel.set_material_instance_parent(m, unreal.load_asset(SRC[key]))
        for n, v in cfg.get("scalar", {}).items(): mel.set_material_instance_scalar_parameter_value(m, n, v)
        for n, v in cfg.get("vector", {}).items(): mel.set_material_instance_vector_parameter_value(m, n, unreal.LinearColor(*v))
        for n, v in cfg.get("tex", {}).items(): mel.set_material_instance_texture_parameter_value(m, n, unreal.load_asset(v))
        for n, v in cfg.get("switch", {}).items(): mel.set_material_instance_static_switch_parameter_value(m, n, v)
        mel.update_material_instance(m); eal.save_asset(p); return m
    M = {k: inst(k) for k in SRC}; out["made"] = [k for k, v in M.items() if v]
    h = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "GroomHead"); c = h.skeletal_mesh_component
    for i, n in enumerate(str(s) for s in c.get_material_slot_names()):
        k = "eyeL" if n.startswith("eyeLeft") else "eyeR" if n.startswith("eyeRight") else "shadow" if n.startswith("eyeshell") else "tear" if n.startswith("eyeEdge") else "lash" if n.startswith("eyelashes") else None
        if k and M[k]: c.set_material(i, M[k])
    sl = [str(s) for s in c.get_material_slot_names()]      # tear-duct blend piece (cartilage mesh): the plugin ships no material for it, so it takes the head skin material (it is UV-mapped into the head texture); "cartilage": {"off": true} hides it
    if "cartilage_shader_shader" in sl: c.set_material(sl.index("cartilage_shader_shader"), unreal.load_asset("/MetaHumanCharacter/Materials/M_Hide") if (P.get("cartilage") or {"off": True}).get("off") else c.get_material(sl.index("head_shader_shader"))); out["cartilage"] = not (P.get("cartilage") or {"off": True}).get("off")
    lg = next((x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "GroomLashes"), None)      # lash "groom": cards hidden, strand lashes shown; "off": both hidden
    if lg: lg.set_is_temporarily_hidden_in_editor(not (P.get("lash") or {}).get("groom")); out["lash_groom_shown"] = bool((P.get("lash") or {}).get("groom"))
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_eyes.json", "w"))
