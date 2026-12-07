import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "BuiltMH"); f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face")
    for i, s in enumerate(f.get_material_slot_names()):
        m = f.get_material(i); d = {"cls": m.get_class().get_name(), "name": m.get_name()}
        for n in ("Basecolor Baked", "Iris Basecolor Baked", "Sclera Basecolor Baked"):
            try:
                t = m.get_texture_parameter_value(n) if isinstance(m, unreal.MaterialInstanceDynamic) else unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(m, n)
                if t: d[n] = t.get_name()
            except Exception: pass
        out[str(s)] = d
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_sk3.json", "w"), indent=0)
