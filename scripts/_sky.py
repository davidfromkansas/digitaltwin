import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_sky.json"))
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == "SkyLight":
            c = a.get_component_by_class(unreal.SkyLightComponent)
            out["was"] = {k: str(c.get_editor_property(k)) for k in ("lower_hemisphere_is_black", "lower_hemisphere_color", "intensity", "real_time_capture", "source_type")}
            for k, v in A.items():
                if k == "intensity": c.set_intensity(v)
                elif k == "lower_hemisphere_color": c.set_editor_property(k, unreal.LinearColor(*v))
                else: c.set_editor_property(k, v)
            c.recapture_sky()
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_sky.json", "w"))
