"""Kelvin-based build, test on a copy: /Game/TwinPreset/Kelvin_David = a copy of the plugin preset Kelvin, with David's face shape brought in by MetaHuman's own DNA import (ImportFromFaceDna, whole rig NOT imported:
the preset's editable face model is fitted to the DNA's neutral shape, so skin, eyes, lashes and grooms stay the preset's and are refitted by the tool). Then its preview actor is spawned at x=150 as "PresetMH".
Our own assets (fit54t, fit54u) are only read. args scripts/_kd.json {"dna": path, "fresh": bool, "align": "NONE"|...} -> export/take6_groom/mh_kelvin_david.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_kd.json")); eal = unreal.EditorAssetLibrary; dst = A.get("dst", "/Game/TwinPreset/Kelvin_David"); s = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if x.get_actor_label() == "PresetMH": x.destroy_actor()
    if A.get("fresh") and eal.does_asset_exist(dst):
        unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(unreal.load_asset(dst)); eal.delete_asset(dst)
    ch = unreal.load_asset(dst) if eal.does_asset_exist(dst) else eal.duplicate_asset("/MetaHumanCharacter/Optional/Presets/Kelvin", dst)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets(assets=[ch]); out["editing"] = s.is_object_added_for_editing(ch)
    if A.get("dna"):
        p = unreal.ImportFromDNAParams(); p.set_editor_property("import_whole_rig", False); out["params"] = str(p)
        if A.get("align"): p.set_editor_property("alignment_options", getattr(unreal.AlignmentOptions, A["align"]))
        out["import"] = str(s.import_from_face_dna(ch, A["dna"], p)); s.commit_face_state(ch)
    a = s.spawn_meta_human_actor(character=ch); a.set_actor_label("PresetMH"); a.set_actor_location(unreal.Vector(150, 0, 0), False, False); out["actor"] = a.get_name()
    if A.get("save"): out["saved"] = eal.save_asset(dst)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_kelvin_david.json", "w"), indent=1)
