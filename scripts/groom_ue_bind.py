"""Create a groom binding (David_Hair -> fit54t head skeletal mesh) and attach the groom component to the head's skeletal mesh component with it."""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    eal = unreal.EditorAssetLibrary; P = "/Game/Twin6Groom/David_Hair_Binding"
    g = unreal.load_asset("/Game/Twin6Groom/David_Hair"); skm = unreal.load_asset("/Game/Twin6L2/Export_fit54t/David6_fit54t_Head")
    if eal.does_asset_exist(P): eal.delete_asset(P)
    b = unreal.AssetToolsHelpers.get_asset_tools().create_asset("David_Hair_Binding", "/Game/Twin6Groom", unreal.GroomBindingAsset, unreal.GroomBindingFactory())
    b.set_editor_property("groom", g); b.set_editor_property("target_skeletal_mesh", skm)
    try: b.build(); out["build"] = "called"
    except Exception as e: out["build"] = repr(e)
    eal.save_asset(P); out["binding"] = b.get_path_name()
    for k in ("groom_binding_type", "num_interpolation_points", "matching_section"):
        try: out[k] = str(b.get_editor_property(k))
        except Exception as e: out[k] = "n/a"
    ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); A = {x.get_actor_label(): x for x in ess.get_all_level_actors()}
    h, ga = A["GroomHead"], A["GroomHair"]; c = ga.get_component_by_class(unreal.GroomComponent)
    ga.root_component.attach_to_component(h.skeletal_mesh_component, "", unreal.AttachmentRule.KEEP_RELATIVE, unreal.AttachmentRule.KEEP_RELATIVE, unreal.AttachmentRule.KEEP_RELATIVE, False)
    c.set_editor_property("binding_asset", b)
    out["parent"] = c.get_attach_parent().get_class().get_name(); out["comp_binding"] = c.get_editor_property("binding_asset").get_name()
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_bind.json", "w"), indent=1)
