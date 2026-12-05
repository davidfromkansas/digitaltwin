import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_mv.json")); ac = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    a = ac[A["label"]]; a.set_actor_location(unreal.Vector(*A["loc"]), False, False); out["loc"] = str(a.get_actor_location())
    for q in a.get_components_by_class(unreal.SkeletalMeshComponent):
        q.set_editor_property("lighting_channels", unreal.LightingChannels(channel0=True, channel1=True, channel2=False))
        if q.get_name() == "Face": out["eyes"] = [str(q.get_socket_location(b)) for b in ("FACIAL_L_Eye", "FACIAL_R_Eye")]

except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_mv.json", "w"))
