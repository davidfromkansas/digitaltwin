import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; A = json.load(open(f"{R}/scripts/_gv.json"))
ac = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
for lb in A["labels"]: ac[lb].get_component_by_class(unreal.GroomComponent).set_visibility(A["show"], False)
