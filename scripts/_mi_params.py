import unreal, json
out = {}; mel = unreal.MaterialEditingLibrary
try:
    m = unreal.load_asset("/Game/Twin6Groom/MI_David_eyeL"); d = {}
    for n in mel.get_scalar_parameter_names(m): d[str(n)] = round(mel.get_material_instance_scalar_parameter_value(m, n), 4)
    for n in mel.get_vector_parameter_names(m): c = mel.get_material_instance_vector_parameter_value(m, n); d[str(n)] = [round(v, 3) for v in (c.r, c.g, c.b, c.a)]
    for n in mel.get_texture_parameter_names(m): t = mel.get_material_instance_texture_parameter_value(m, n); d["T:" + str(n)] = t.get_path_name() if t else None
    for n in mel.get_static_switch_parameter_names(m): d["S:" + str(n)] = mel.get_material_instance_static_switch_parameter_value(m, n)
    out = d
except Exception as e: out["err"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_mi_params.json", "w"))
