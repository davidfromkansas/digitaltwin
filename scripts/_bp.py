import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    lg = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "GroomLashes")
    for c in lg.get_components_by_class(unreal.GroomComponent):
        c.set_cast_shadow(False); c.set_editor_property("cast_contact_shadow", False); out["ok"] = True
        g = c.groom_asset; out["grp"] = [(r.get_editor_property("hair_raster_scale"), r.get_editor_property("stable_rasterization"), r.get_editor_property("scatter_scene_lighting")) for r in [x.get_editor_property("strands_raytracing") if False else x.get_editor_property("advanced_settings") for x in g.get_editor_property("hair_groups_rendering")]]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_bp.json", "w"), indent=1)
