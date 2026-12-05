import unreal, json
out = {}
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); out["world"] = w.get_path_name()
    out["labels"] = [a.get_actor_label() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if not a.get_actor_label().startswith(("Landscape", "HLOD"))]
except Exception as e: out["err"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_lvl.json", "w"))
