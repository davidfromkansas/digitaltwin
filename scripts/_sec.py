import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_sec.json"))
    a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "BuiltMH"); f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face")
    for i, s in enumerate(f.get_material_slot_names()):
        if str(s).startswith(tuple(A["slots"])):
            for lod in range(8): f.show_material_section(i, i, A["show"], lod)
            out[str(s)] = A["show"]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_sec.json", "w"))
