import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; P = "/Game/Twin6Groom/M_DavidHair"
    m = unreal.load_asset(P) if eal.does_asset_exist(P) else unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_DavidHair", "/Game/Twin6Groom", unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_HAIR); m.set_editor_property("used_with_hair_strands", True); m.set_editor_property("two_sided", True)
    def const(v, y, prop, cls=unreal.MaterialExpressionConstant):
        e = mel.create_material_expression(m, cls, -400, y)
        if cls is unreal.MaterialExpressionConstant3Vector: e.set_editor_property("constant", unreal.LinearColor(*v, 1))
        else: e.set_editor_property("r", v)
        mel.connect_material_property(e, "", prop); return e
    const((0.0012, 0.0011, 0.0011), 0, unreal.MaterialProperty.MP_BASE_COLOR, unreal.MaterialExpressionConstant3Vector)
    const(0.45, 150, unreal.MaterialProperty.MP_ROUGHNESS); const(0.15, 250, unreal.MaterialProperty.MP_SPECULAR)
    const(0.0, 350, unreal.MaterialProperty.MP_METALLIC)      # hair model: scatter
    const(1.0, 450, unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.recompile_material(m); eal.save_asset(P)
    g = unreal.load_asset("/Game/Twin6Groom/David_Hair"); hm = g.get_editor_property("hair_groups_materials"); out["slots"] = len(hm)
    for s in hm: s.set_editor_property("material", m)
    g.set_editor_property("hair_groups_materials", hm); eal.save_asset("/Game/Twin6Groom/David_Hair")
    ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in ess.get_all_level_actors():
        if a.get_actor_label() == "GroomHair":
            c = a.get_component_by_class(unreal.GroomComponent); c.set_material(0, m); out["set"] = True
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_mat.json", "w"))
