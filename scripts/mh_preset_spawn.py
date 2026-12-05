"""Preset MetaHuman check (comparison only): copy a plugin preset to /Game/TwinPreset, open it in the MetaHuman Character editor and spawn its preview actor in the review level, 150 cm to the side of our head.
Nothing of ours is changed; the actor is transient (owned by the MetaHuman subsystem). args: scripts/_preset_args.json {"name": "Kelvin"} -> export/take6_groom/mh_preset.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    n = json.load(open(f"{R}/scripts/_preset_args.json"))["name"]; eal = unreal.EditorAssetLibrary; dst = f"/Game/TwinPreset/{n.replace('-', '_')}"
    ch = unreal.load_asset(dst) if eal.does_asset_exist(dst) else eal.duplicate_asset(f"/MetaHumanCharacter/Optional/Presets/{n}", dst)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets(assets=[ch])
    s = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); a = s.spawn_meta_human_actor(character=ch)
    a.set_actor_label("PresetMH"); a.set_actor_location(unreal.Vector(150, 0, 0), False, False)
    o, e = a.get_actor_bounds(False); out.update(actor=a.get_name(), origin=[o.x, o.y, o.z], extent=[e.x, e.y, e.z], comps=[f"{c.get_class().get_name()}:{c.get_name()}" for c in a.get_components_by_class(unreal.SceneComponent)])
    out["head_settings"] = str(ch.get_editor_property("head_model_settings"))[:600]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_preset.json", "w"), indent=1)
