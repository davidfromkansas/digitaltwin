import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    mel = unreal.MaterialEditingLibrary
    for k in ("tear", "shadow"):
        m = unreal.load_asset(f"/Game/Twin6Groom/MI_David_{k}"); p = m.get_base_material()
        out[k] = dict(parent=p.get_path_name(), blend=str(p.get_editor_property("blend_mode")), shading=str(p.get_editor_property("shading_model")),
                      scalar={str(n): mel.get_material_instance_scalar_parameter_value(m, n) for n in mel.get_scalar_parameter_names(m)},
                      vector={str(n): str(mel.get_material_instance_vector_parameter_value(m, n)) for n in mel.get_vector_parameter_names(m)},
                      tex={str(n): mel.get_material_instance_texture_parameter_value(m, n).get_name() if mel.get_material_instance_texture_parameter_value(m, n) else None for n in mel.get_texture_parameter_names(m)},
                      switch=[str(n) for n in mel.get_static_switch_parameter_names(m)])
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_q_tear.json", "w"), indent=1)
