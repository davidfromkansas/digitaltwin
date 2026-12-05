import unreal
def log(m): unreal.log(f"[TWIN] {m}")
G = "/MetaHumanCharacter/Optional/Grooms/GroomAssets"
for p in ("Hair/Hair_S_Messy/Hair_S_Messy", "Eyebrows/Eyebrows_M_Natural/Eyebrows_M_Natural"):
    g = unreal.load_asset(f"{G}/{p}")
    try:
        cg = g.get_editor_property("hair_groups_cards")
        log(f"cards {p}: {str(cg[0])[:1500]}")
    except Exception as e:
        log(f"cards {p} err {e}")
c = unreal.load_asset("/Game/Twin/David")
mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(c)
if not mh.is_object_added_for_editing(c):
    mh.try_add_object_to_edit(c)
es = c.eyes_settings
for eye in (es.eye_left, es.eye_right):
    i = eye.iris
    i.primary_color_u, i.primary_color_v = 0.86, 0.14
    i.secondary_color_u, i.secondary_color_v = 0.9, 0.07
    i.global_saturation = 1.0
    eye.iris = i
mh.commit_eyes_settings(c, es)
unreal.EditorAssetLibrary.save_loaded_asset(c)
log(f"eyes committed pu={c.eyes_settings.eye_left.iris.primary_color_u} pv={c.eyes_settings.eye_left.iris.primary_color_v}")
if mh.is_object_added_for_editing(c):
    mh.remove_object_to_edit(c)
exec(open("C:/Users/Administrator/repos/metahuman-twin/scripts/export_only.py", encoding="utf-8").read())
