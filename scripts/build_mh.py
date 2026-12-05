import unreal
def log(m): unreal.log(f"[TWIN] {m}")
try:
    c = unreal.load_asset("/Game/Twin/David")
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(c)
    mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    if not mh.is_object_added_for_editing(c):
        mh.try_add_object_to_edit(c)
    log(f"can build: {mh.can_build_meta_human(c, True)}")
    p = unreal.MetaHumanCharacterEditorBuildParameters()
    p.pipeline_type = unreal.MetaHumanDefaultPipelineType.CINEMATIC
    p.pipeline_quality = unreal.MetaHumanQualityLevel.CINEMATIC
    p.name_override = "David_Built"
    mh.build_meta_human(c, p)
    log("built")
    mh.remove_object_to_edit(c)
    tex = [a for a in unreal.EditorAssetLibrary.list_assets("/Game/MetaHumans", True, False) if "Texture" in unreal.EditorAssetLibrary.find_asset_data(a).asset_class_path.asset_name or "/T_" in a]
    log(f"textures: {len(tex)}")
    for a in tex[:60]: log(f"tex {a}")
except Exception as e:
    unreal.log_error(f"[TWIN] BUILD FAILED: {e}")
