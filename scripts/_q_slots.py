import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == "GroomHead":
            c = a.skeletal_mesh_component; names = [str(n) for n in c.get_material_slot_names()]
            for i, n in enumerate(names):
                m = c.get_material(i); out[n] = [m.get_path_name() if m else None, str(m.get_editor_property("blend_mode")) if m and isinstance(m, unreal.Material) else None]
except Exception as e: out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_slots.json", "w"), indent=1)
