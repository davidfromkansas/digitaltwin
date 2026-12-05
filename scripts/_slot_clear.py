import unreal, json
out = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "GroomHead":
        c = a.skeletal_mesh_component
        for i, n in enumerate([str(n) for n in c.get_material_slot_names()]):
            if n.split("_")[0] in ("eyeshell", "cartilage", "saliva"): c.set_material(i, None)      # drop the component override: back to the mesh's own material
            m = c.get_material(i); out[n] = m.get_path_name() if m else None
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_slots.json", "w"), indent=1)
