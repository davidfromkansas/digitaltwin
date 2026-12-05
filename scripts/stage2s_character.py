"""Stage 2: MetaHuman Character from the identity, cloud textures + auto-rig, export for Blender."""
import unreal

STORAGE = "/Game/Twin"
EXPORT_DIR = "C:/Users/Administrator/repos/metahuman-twin/export"


def log(msg):
    unreal.log(f"[TWIN] {msg}")


def run():
    identity = unreal.load_asset(f"{STORAGE}/DavidIdentity.DavidIdentity")
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = f"{STORAGE}/David"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        character = unreal.load_asset(path)
    else:
        character = tools.create_asset("David", STORAGE, unreal.MetaHumanCharacter,
                                       unreal.new_object(type=unreal.MetaHumanCharacterFactoryNew))
    mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(character)
    if not mh.is_object_added_for_editing(character) and not mh.try_add_object_to_edit(character):
        raise RuntimeError("character could not be opened for edit")
    try:
        if character.get_editor_property("has_face_dna") if hasattr(character, "has_face_dna") else True:
            try:
                mh.remove_face_rig(character)
                log("removed old rig")
            except Exception as e:
                log(f"remove_face_rig: {e}")
        p = unreal.ImportFromIdentityParams()
        p.use_eye_meshes = False
        p.use_teeth_mesh = True
        p.use_metric_scale = True
        r = mh.import_from_identity(character, identity, p)
        if r != unreal.ImportErrorCode.SUCCESS:
            raise RuntimeError(f"import_from_identity: {r}")
        log("conformed character from identity")
        import json
        E = json.load(open("C:/Users/Administrator/repos/metahuman-twin/scripts/sculpt_final.json"))["deltas"]
        idx = [int(k) for k in E]; mh.translate_face_landmarks(character, idx, [unreal.Vector(*E[str(k)]) for k in idx])
        mh.commit_face_state(character)
        log(f"sculpted {len(idx)} landmarks")

        rig = unreal.MetaHumanCharacterAutoRiggingRequestParams()
        rig.blocking = True
        rig.report_progress = False
        rig.rig_type = unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
        mh.request_auto_rigging(character, rig)
        log("auto-rigged")

        R = unreal.RequestTextureResolution
        skin = character.skin_settings
        res = skin.desired_texture_sources_resolutions
        for k in ("face_albedo", "face_normal", "face_cavity"):
            res.set_editor_property(k, R.RES8K)
        for k in ("face_animated_maps", "body_albedo", "body_normal", "body_cavity", "body_masks"):
            res.set_editor_property(k, R.RES4K)
        skin.desired_texture_sources_resolutions = res
        mh.commit_skin_settings(character, skin)
        tex = unreal.MetaHumanCharacterTextureRequestParams()
        tex.blocking = True
        tex.report_progress = False
        mh.request_texture_sources(character, tex)
        log("textures downloaded")

        unreal.EditorAssetLibrary.save_loaded_asset(character)

    finally:
        if mh.is_object_added_for_editing(character):
            mh.remove_object_to_edit(character)
    unreal.EditorAssetLibrary.save_directory(STORAGE)
    log("STAGE2B DONE")


try:
    run()
except Exception as e:
    unreal.log_error(f"[TWIN] STAGE2 FAILED: {e}")
