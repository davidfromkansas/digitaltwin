import unreal
def log(m): unreal.log(f"[TWIN] {m}")
mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
ch = unreal.load_asset("/Game/Twin/David")
try:
    mh.try_add_object_to_edit(ch)
except Exception as e: log(f"add {e}")
lm = mh.get_face_landmarks(ch)
log("LMN " + str(len(lm)))
for i, v in enumerate(lm): log(f"LM {i} {v.x:.2f} {v.y:.2f} {v.z:.2f}")
