"""Lash strands follow the lid: groom binding (David_Lashes -> the fit54u head) made with GroomLibrary (the engine's own create-and-build call), then set on the GroomLashes component.
Args: scripts/_bind_args.json {"step": "create" | "assign"} - two separate runs, so the binding is built and saved before any component asks for it."""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}; A = json.load(open(f"{R}/scripts/_bind_args.json"))
try:
    eal = unreal.EditorAssetLibrary; GN = A.get("groom", "David_Lashes"); P = f"/Game/Twin6Groom/{GN}_Binding"      # "groom": "David_Brows" + "actor": "GroomBrows" binds the brows to the brow skin the same way
    if A["step"] == "create":
        g = unreal.load_asset(f"/Game/Twin6Groom/{GN}"); skm = unreal.load_asset("/Game/Twin6L2/Export_fit54u/David6_fit54u_Head")
        if eal.does_asset_exist(P): eal.delete_asset(P)
        b = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(P, g, skm, 100, None, 0)
        out["binding"] = b.get_path_name() if b else None
        if b:
            for k in ("source_mesh_requested_lod", "source_mesh_used_lod", "target_mesh_requested_min_lod", "target_mesh_used_min_lod", "matching_section"): out[k] = str(b.get_editor_property(k))
            out["groups"] = len(b.get_editor_property("group_infos")); eal.save_asset(b.get_path_name())
    else:
        b = unreal.load_asset(A.get("path", P))
        ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); AC = {x.get_actor_label(): x for x in ess.get_all_level_actors()}
        h, ga = AC["GroomHead"], AC[A.get("actor", "GroomLashes")]; c = ga.get_component_by_class(unreal.GroomComponent)
        ga.root_component.attach_to_component(h.skeletal_mesh_component, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        c.set_editor_property("binding_asset", b); out["comp_binding"] = c.get_editor_property("binding_asset").get_name()
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_bind_lash.json", "w"), indent=1)
