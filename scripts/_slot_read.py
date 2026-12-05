import unreal, json
out = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "GroomHead":
        c = a.skeletal_mesh_component; sm = c.get_skeletal_mesh_asset(); out["mesh"] = sm.get_path_name()
        out["asset"] = {str(m.material_slot_name): (m.material_interface.get_path_name() if m.material_interface else None) for m in sm.materials}
        ov = c.get_editor_property("override_materials"); out["override"] = [(m.get_path_name() if m else None) for m in ov]
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_slots.json", "w"), indent=1)
