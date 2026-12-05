import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    out["actors"] = [[a.get_actor_label(), a.get_class().get_name(), [round(v) for v in (a.get_actor_rotation().pitch, a.get_actor_rotation().yaw, a.get_actor_rotation().roll)]] for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()]
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_q.json", "w"))
