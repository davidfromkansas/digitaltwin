import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "BuiltMH"); f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face"); mel = unreal.MaterialEditingLibrary
    m = f.get_material(0); out["m"] = m.get_path_name(); p = m.get_editor_property("parent"); out["parent"] = p.get_path_name(); b = m.get_base_material()
    out["tex"] = {str(n): (m.get_texture_parameter_value(n).get_path_name() if m.get_texture_parameter_value(n) else None) for n in mel.get_texture_parameter_names(b)}
    out["scalar"] = {str(n): round(m.get_scalar_parameter_value(n), 4) for n in mel.get_scalar_parameter_names(b)}
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_hp.json", "w"), indent=0)
