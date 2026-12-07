import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; o = {}
a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "BuiltMH")
for c in a.get_components_by_class(unreal.SkeletalMeshComponent): o[c.get_name()] = [c.get_editor_property("forced_lod_model"), c.get_predicted_lod_level() if hasattr(c, "get_predicted_lod_level") else None]; c.set_forced_lod(1)
for c in a.get_components_by_class(unreal.LODSyncComponent) if hasattr(unreal, "LODSyncComponent") else []: o["lodsync"] = [c.get_editor_property("forced_lod"), c.get_editor_property("num_lo_ds") if False else None]; c.set_editor_property("forced_lod", 0)
json.dump(o, open(f"{R}/export/take6_groom/_fl.json", "w"))
