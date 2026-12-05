import unreal, json
json.dump(sorted(f"{x.get_actor_label()}|{x.get_actor_location().x:.0f}|{x.is_temporarily_hidden_in_editor()}" for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()), open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_ls.json", "w"))
