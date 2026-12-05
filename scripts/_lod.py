import unreal, json
out = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "GroomHead":
        c = a.skeletal_mesh_component; out["forced_before"] = c.get_forced_lod(); out["pred"] = c.get_predicted_lod_level(); out["num"] = c.get_num_lo_ds(); c.set_forced_lod(1); out["forced"] = c.get_forced_lod()
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_lod.json", "w"))
