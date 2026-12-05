"""Skin test on the fit54u review head (component override only; assets untouched): put the preset preview actor's MetaHuman head skin material on our head slot, to see the stock skin shader on David's shape.
args scripts/_skin_borrow.json {"on": true}; off restores /Game/Twin6Groom/M_DavidSkin. -> export/take6_groom/mh_skin_borrow.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    on = json.load(open(f"{R}/scripts/_skin_borrow.json")).get("on", True); acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    h = next(x for x in acts if x.get_actor_label() == "GroomHead").skeletal_mesh_component; sl = [str(s) for s in h.get_material_slot_names()]; i = sl.index("head_shader_shader")
    if on:
        p = next(x for x in acts if x.get_actor_label() == "PresetMH"); f = next(c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Face")
        m = f.get_material([str(s) for s in f.get_material_slot_names()].index("head_shader_shader")); h.set_material(i, m); out["set"] = m.get_path_name()
        out["tex"] = {str(n): (lambda t: t.get_path_name() if t else None)(m.get_texture_parameter_value(n)) for n in unreal.MaterialEditingLibrary.get_texture_parameter_names(m.get_base_material())}
    else: h.set_material(i, unreal.load_asset("/Game/Twin6Groom/M_DavidSkin")); out["set"] = "M_DavidSkin"
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_skin_borrow.json", "w"), indent=1)
