import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "BuiltMH"); f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face"); L = unreal.MaterialEditingLibrary
    for i, s in enumerate(f.get_material_slot_names()):
        s = str(s)
        if s.startswith(("head_shader", "eyeshell", "eyeLeft")):
            m = f.get_material(i); b = m
            while not isinstance(b, unreal.Material): b = b.get_editor_property("parent")
            out[s] = {"tex": {str(n): m.get_texture_parameter_value(n).get_path_name() if m.get_texture_parameter_value(n) else None for n in L.get_texture_parameter_names(b)}, "scalar": {str(n): m.get_scalar_parameter_value(n) for n in L.get_scalar_parameter_names(b)}, "base": b.get_path_name()}
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_mi_dump.json", "w"), indent=1)
