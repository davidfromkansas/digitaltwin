import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; A = json.load(open(f"{R}/scripts/_sun.json")); o = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "DirectionalLight":
        c = a.get_component_by_class(unreal.DirectionalLightComponent); o["was"] = {k: str(c.get_editor_property(k)) for k in ("cast_shadows", "contact_shadow_length", "shadow_bias", "shadow_slope_bias", "light_source_angle", "dynamic_shadow_cascades", "shadow_sharpen")}
        if "cast" in A: c.set_cast_shadows(A["cast"])
        for k, v in A.get("props", {}).items(): c.set_editor_property(k, v)
json.dump(o, open(f"{R}/export/take6_groom/_sun.json", "w"))
