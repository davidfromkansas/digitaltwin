import unreal, json
out = {}
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    res = []
    for root in ("/MetaHumanCharacter", "/MetaHuman", "/MetaHumanSDK", "/Game"):
        for a in ar.get_assets_by_path(root, recursive=True):
            n = str(a.asset_name); c = str(a.asset_class_path.asset_name)
            if any(k in n.lower() for k in ("eye", "lacrimal", "tear", "sclera", "iris", "occlusion", "lash")) and c in ("Material", "MaterialInstanceConstant", "Texture2D", "MaterialFunction"):
                res.append([c, str(a.package_name)])
    out["assets"] = res
    h = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "GroomHead"); c = h.skeletal_mesh_component
    out["slots"] = [[str(n), c.get_skeletal_mesh_asset().materials[i].material_interface.get_path_name() if c.get_skeletal_mesh_asset().materials[i].material_interface else None] for i, n in enumerate(c.get_material_slot_names())]
except Exception as e: out["err"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_eyeprobe.json", "w"), indent=0)
