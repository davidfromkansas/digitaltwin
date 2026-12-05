import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "PresetMH")
    out["loc"] = str(a.get_actor_location()); out["rot"] = str(a.get_actor_rotation())
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        d = {}
        for b in ("head", "FACIAL_L_Eye", "FACIAL_R_Eye"):
            try: v = c.get_socket_location(b); d[b] = [v.x, v.y, v.z]
            except Exception as e: d[b] = repr(e)
        d["mats"] = [f"{s}={c.get_material(i).get_path_name() if c.get_material(i) else None}" for i, s in enumerate(c.get_material_slot_names())][:14]
        out[c.get_name()] = d
    for c in a.get_components_by_class(unreal.GroomComponent):
        g = c.get_editor_property("groom_asset"); out["groom_" + c.get_name()] = g.get_path_name() if g else None
    h = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "GroomHead"); v = h.skeletal_mesh_component.get_socket_location("FACIAL_L_Eye"); out["ours_L_eye"] = [v.x, v.y, v.z]; out["ours_rot"] = str(h.get_actor_rotation())
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_preset_info.json", "w"), indent=1)
