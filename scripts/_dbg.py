import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    actor = next(a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == "GroomHead"); c = actor.skeletal_mesh_component
    out["playing"] = c.is_playing(); out["pos"] = c.get_position(); out["mode"] = str(c.get_animation_mode())
    out["pp"] = str(c.get_editor_property("override_post_process_anim_bp") if hasattr(c, "override_post_process_anim_bp") else "?")
    ai = c.get_anim_instance(); out["ai"] = str(ai); pi = c.get_post_process_instance(); out["ppi"] = str(pi)
    for n in ("CTRL_expressions_eyeBlinkL",):
        try: out[n] = ai.get_curve_value(n)
        except Exception as e: out[n] = repr(e)
    for b in ("FACIAL_L_EyelidUpperA", "FACIAL_L_EyelidUpperA1", "FACIAL_L_EyelidUpperA2"):
        try: t = c.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_COMPONENT); out[b] = [round(t.translation.x, 3), round(t.translation.y, 3), round(t.translation.z, 3)]
        except Exception as e: out[b] = repr(e)
    out["ud"] = [type(x).__name__ for x in c.get_skeletal_mesh_asset().get_editor_property("asset_user_data")]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_dbg.json", "w"), indent=1)
