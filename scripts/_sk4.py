import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    ac = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; a = ac["BuiltMH"]; f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face")
    out["face"] = {"lc": str(f.get_editor_property("lighting_channels")), "forced_lod": f.get_editor_property("forced_lod_model"), "loc": str(a.get_actor_location()), "vis": f.is_visible()}
    for i, s in enumerate(f.get_material_slot_names()):
        if str(s).startswith(("eyeRight", "eyeshell")):
            m = f.get_material(i); p = m.get_editor_property("parent") if isinstance(m, unreal.MaterialInstance) else None; d = {"name": m.get_name(), "parent": p.get_name() if p else None}
            if isinstance(m, unreal.MaterialInstanceDynamic):
                d["sc"] = {str(n): round(m.get_scalar_parameter_value(n), 3) for n in unreal.MaterialEditingLibrary.get_scalar_parameter_names(p) if abs(m.get_scalar_parameter_value(n) - unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(p, n)) > 1e-4}
            out[str(s)] = d
    out["groom_vis"] = {c.get_name(): c.is_visible() for c in a.get_components_by_class(unreal.GroomComponent)}
    for lb in ("BuiltHair", "BuiltBrows", "BuiltLashes"):
        if lb in ac: g = ac[lb].get_component_by_class(unreal.GroomComponent); out[lb] = {"vis": g.is_visible(), "hidden_ed": ac[lb].is_temporarily_hidden_in_editor(), "asset": g.get_editor_property("groom_asset").get_name(), "binding": (lambda b: b.get_name() if b else None)(g.get_editor_property("binding_asset")), "parent": str(ac[lb].get_attach_parent_actor().get_actor_label() if ac[lb].get_attach_parent_actor() else None)}
    out["lights"] = {x.get_actor_label(): round(x.get_component_by_class(unreal.LightComponentBase).get_editor_property("intensity"), 3) for x in ac.values() if x.get_component_by_class(unreal.LightComponentBase)}
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_sk4.json", "w"), indent=1)
