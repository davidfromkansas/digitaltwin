"""Spawn the brow groom in the open level, attach it to the head bone of GroomHead and give it the hair material (run after groom_ue_scene.py setup)."""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); acts = {x.get_actor_label(): x for x in ess.get_all_level_actors()}
    if "GroomBrows" in acts: acts["GroomBrows"].destroy_actor()
    g = ess.spawn_actor_from_object(unreal.load_asset("/Game/Twin6Groom/David_Brows"), unreal.Vector(0, 0, 0)); g.set_actor_label("GroomBrows"); sk = acts["GroomHead"].skeletal_mesh_component
    g.root_component.attach_to_component(sk, "head", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; P = "/Game/Twin6Groom/M_DavidBrow"      # brows: soft dark brown, matte (David's read grey-brown with skin showing through, not black like the head hair)
    m = unreal.load_asset(P) if eal.does_asset_exist(P) else unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_DavidBrow", "/Game/Twin6Groom", unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m); m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_HAIR); m.set_editor_property("used_with_hair_strands", True); m.set_editor_property("two_sided", True)
    for v, prop in (((0.045, 0.035, 0.03), unreal.MaterialProperty.MP_BASE_COLOR), (0.7, unreal.MaterialProperty.MP_ROUGHNESS), (0.05, unreal.MaterialProperty.MP_SPECULAR), (0.0, unreal.MaterialProperty.MP_METALLIC)):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector if isinstance(v, tuple) else unreal.MaterialExpressionConstant, -400, 0)
        e.set_editor_property("constant", unreal.LinearColor(*v, 1)) if isinstance(v, tuple) else e.set_editor_property("r", v)
        mel.connect_material_property(e, "", prop)
    mel.recompile_material(m); eal.save_asset(P)
    g.get_component_by_class(unreal.GroomComponent).set_material(0, m)
    o, e = g.get_actor_bounds(False); out["brows"] = [[round(v, 1) for v in (o.x, o.y, o.z)], [round(v, 1) for v in (e.x, e.y, e.z)]]; out["socket"] = str(g.root_component.get_attach_socket_name())
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_brows.json", "w"))
