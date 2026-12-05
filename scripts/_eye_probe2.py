import unreal, json
out = {}
try:
    mel = unreal.MaterialEditingLibrary
    for p in ("/MetaHumanCharacter/Materials/MI_Eye_Left_MHC", "/MetaHumanCharacter/Lookdev_UHM/Eye/Materials/MI_eye_occlusion_unified", "/MetaHumanCharacter/Lookdev_UHM/Eye/Materials/MI_eye_lacrimal_fluid_unified", "/MetaHumanCharacter/Materials/MI_Eyelashes_HigherLODs"):
        m = unreal.load_asset(p); d = {"parent": m.get_editor_property("parent").get_path_name()}
        d["scalar"] = {str(n): round(mel.get_material_instance_scalar_parameter_value(m, n), 4) for n in mel.get_scalar_parameter_names(m)}
        d["vector"] = {str(n): [round(v, 3) for v in mel.get_material_instance_vector_parameter_value(m, n).to_tuple()] for n in mel.get_vector_parameter_names(m)}
        d["tex"] = {str(n): (mel.get_material_instance_texture_parameter_value(m, n).get_path_name() if mel.get_material_instance_texture_parameter_value(m, n) else None) for n in mel.get_texture_parameter_names(m)}
        d["switch"] = {str(n): mel.get_material_instance_static_switch_parameter_value(m, n) for n in mel.get_static_switch_parameter_names(m)}
        out[p.split("/")[-1]] = d
except Exception as e: out["err"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_eyeprobe2.json", "w"), indent=0)
