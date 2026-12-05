import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); a = next(x for x in acts if x.get_actor_label() == "PresetMH")
    for c in a.get_components_by_class(unreal.GroomComponent):
        d = {}; g = c.get_editor_property("groom_asset"); b = c.get_editor_property("binding_asset"); d["groom"] = g.get_path_name() if g else None; d["binding"] = b.get_path_name() if b else None; d["attach"] = c.get_attach_parent().get_name() if c.get_attach_parent() else None
        if b:
            for p in ("source_skeletal_mesh", "target_skeletal_mesh", "num_interpolation_points", "matching_section", "groom_binding_type"):
                try: v = b.get_editor_property(p); d[p] = v.get_path_name() if hasattr(v, "get_path_name") else str(v)
                except Exception as e: d[p] = "ERR " + repr(e)[:60]
        d["mats"] = [c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
        out[c.get_name()] = d
    out["labels"] = [x.get_actor_label() for x in acts]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_groom_info.json", "w"), indent=1)
