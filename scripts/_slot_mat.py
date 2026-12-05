import unreal, json
A = json.load(open("C:/Users/Administrator/repos/metahuman-twin/scripts/_hide_args.json"))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "GroomHead":
        c = a.skeletal_mesh_component
        for i, n in enumerate([str(n) for n in c.get_material_slot_names()]):
            if n.startswith(A["slot"]) and n[len(A["slot"])] in "LR_": c.set_material(i, unreal.load_asset(A["mat"]))
