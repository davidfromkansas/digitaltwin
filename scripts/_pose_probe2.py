import unreal, json
out = {}
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); out["actors"] = [a.get_actor_label() for a in acts]
    for lab in ("GroomHead", "M3PoseActor"):
        a = next((x for x in acts if x.get_actor_label() == lab), None)
        if a is None: continue
        c = a.skeletal_mesh_component; m = c.get_skeletal_mesh_asset(); o = out[lab] = {"mesh": m.get_path_name()}
        try: o["dna"] = str(m.get_asset_user_data_of_class(unreal.DNAAsset))
        except Exception as e: o["dna_err"] = repr(e)
        o["mesh_pp"] = str(m.get_editor_property("post_process_anim_blueprint")); o["update_in_editor"] = c.get_editor_property("update_animation_in_editor") if hasattr(c, "get_editor_property") else None
        o["tick"] = c.is_component_tick_enabled(); o["pos"] = c.get_position() if hasattr(c, "get_position") else None
except Exception as e: out["err"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_probe.json", "w"), indent=1)
