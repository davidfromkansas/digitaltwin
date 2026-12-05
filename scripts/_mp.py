import unreal, json
o = {}; L = unreal.MaterialEditingLibrary
try:
    for n in ("MI_EyeL_Baked", "MI_Face_EyeShell"):
        m = unreal.load_asset(f"/Game/TwinPreset/Built/KelvinLidZ/Face/Materials/{n}") or unreal.load_asset(f"/Game/TwinPreset/Built/KelvinLidZ/Face/{n}")
        if not m:
            ar = unreal.AssetRegistryHelpers.get_asset_registry(); c = [a for a in ar.get_assets_by_path("/Game/TwinPreset/Built/KelvinLidZ", recursive=True) if str(a.asset_name) == n]; m = c[0].get_asset() if c else None
        o[n] = {"path": m.get_path_name(), "scalar": {str(k): L.get_material_instance_scalar_parameter_value(m, k) for k in L.get_scalar_parameter_names(m)}, "vector": {str(k): str(L.get_material_instance_vector_parameter_value(m, k)) for k in L.get_vector_parameter_names(m)}, "tex": {str(k): (L.get_material_instance_texture_parameter_value(m, k).get_path_name() if L.get_material_instance_texture_parameter_value(m, k) else None) for k in L.get_texture_parameter_names(m)}}
except Exception as e: o["err"] = repr(e)
json.dump(o, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_mp.json", "w"), indent=0)
