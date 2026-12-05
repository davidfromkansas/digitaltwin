import unreal, json
out = {}
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    out["saved"] = unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "/Game/Twin6Groom/Review")
except Exception as e: out["err"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_lvl.json", "w"))
