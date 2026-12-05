import unreal, json
out = {}
try:
    actor = next(a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == "GroomHead"); c = actor.skeletal_mesh_component
    pp = c.get_post_process_instance(); out["pp"] = str(pp); out["anim_mode"] = str(c.get_animation_mode()); out["forced_lod"] = c.get_forced_lod(); out["playing"] = c.is_playing()
    ai = c.get_anim_instance(); out["anim_inst"] = str(ai)
    if pp:
        for t, k in ((unreal.AnimCurveType.MORPH_TARGET_CURVE, "morph"), (unreal.AnimCurveType.ATTRIBUTE_CURVE, "attr")):
            n = pp.get_active_curve_names(t); out[k] = len(n); out[k + "_ex"] = {str(x): round(pp.get_curve_value(x), 3) for x in list(n)[:4]}
    j = "FACIAL_C_Jaw"; out["jaw"] = [round(v, 3) for v in c.get_socket_transform(j, unreal.RelativeTransformSpace.RTS_COMPONENT).translation.to_tuple()]
    out["teeth_lower"] = [round(v, 3) for v in c.get_socket_transform("FACIAL_C_TeethLower", unreal.RelativeTransformSpace.RTS_COMPONENT).translation.to_tuple()]
except Exception as e: out["err"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_probe.json", "w"), indent=1)
