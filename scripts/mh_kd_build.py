"""Kelvin_David copy: check build readiness / request Epic's online rig / build. args scripts/_kdb.json {"step": "check"|"rig"|"tex"|"build"} -> export/take6_groom/mh_kd_build.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_kdb.json")); CH = A.get("char", "/Game/TwinPreset/Kelvin_David"); ch = unreal.load_asset(CH); s = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); out["editing"] = s.is_object_added_for_editing(ch)
    out["methods"] = [m for m in dir(s) if any(k in m for k in ("rig", "build", "texture", "log", "state", "request"))]; out["ch"] = [m for m in dir(ch) if not m.startswith("_")][:80]
    out["can_build"] = s.can_build_meta_human(ch, True)
    if A["step"] == "rig":
        p = unreal.MetaHumanCharacterAutoRiggingRequestParams(); out["rigparams"] = str(p); p.set_editor_property("rig_type", unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES); s.request_auto_rigging(ch, p); out["can_build_after"] = s.can_build_meta_human(ch, True)
    if A["step"] == "tex":
        s.request_texture_sources(ch); out["tex"] = "requested"
    if A["step"] == "build":
        p = unreal.MetaHumanCharacterEditorBuildParameters(); p.set_editor_property("absolute_build_path", "/Game/TwinPreset/Built"); p.set_editor_property("name_override", A.get("name", "KelvinDavid")); out["buildparams"] = str(p); eal = unreal.EditorAssetLibrary; out["saved_char"] = eal.save_asset(CH); s.build_meta_human(ch, p)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_kd_build.json", "w"), indent=1)
