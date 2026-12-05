import unreal
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; at = unreal.AssetToolsHelpers.get_asset_tools(); P = "/Game/Twin6Groom/M_Clay"
m = unreal.load_asset(P) if eal.does_asset_exist(P) else at.create_asset("M_Clay", "/Game/Twin6Groom", unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m)
for v, p in ((0.5, unreal.MaterialProperty.MP_BASE_COLOR), (0.45, unreal.MaterialProperty.MP_ROUGHNESS)):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0); e.set_editor_property("r", v); mel.connect_material_property(e, "", p)
mel.recompile_material(m)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "GroomHead":
        c = a.skeletal_mesh_component
        for i, n in enumerate(str(s) for s in c.get_material_slot_names()):
            if n.startswith("head"): c.set_material(i, m)
