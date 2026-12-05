import unreal, json
mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset("/Game/Twin/David")
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(ch)
if not mh.is_object_added_for_editing(ch): mh.try_add_object_to_edit(ch)
try:
    lm = mh.get_face_landmarks(ch)
    json.dump([[v.x, v.y, v.z] for v in lm], open("C:/Users/Administrator/repos/metahuman-twin/export/landmarks.json", "w"))
    unreal.log(f"[TWIN] landmarks {len(lm)} written")
finally:
    mh.remove_object_to_edit(ch)
