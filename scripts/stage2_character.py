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
    if not mh.try_add_object_to_edit(character):
        raise RuntimeError("character already open for edit")
    try:
        p = unreal.ImportFromIdentityParams()
        p.use_eye_meshes = True
        p.use_teeth_mesh = True
        p.use_metric_scale = True
        r = mh.import_from_identity(character, identity, p)
        if r != unreal.ImportErrorCode.SUCCESS:
            raise RuntimeError(f"import_from_identity: {r}")
        log("conformed character from identity")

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

        dcc = unreal.MetaHumanDCCExportParams()
        dcc.external_path = f"{EXPORT_DIR}/David_DCC"
        dcc.bake_make_up = True
        dcc.compress_in_zip_file = False
        dcc.archive_name = "David_DCC"
        unreal.MetaHumanCharacterExportBlueprintLibrary.export_dcc(character, dcc)
        log("DCC export done")

        geo = unreal.MetaHumanGeometryExportParams()
        geo.project_path = f"{STORAGE}/Export"
        geo.head_skeletal_mesh = True
        geo.body_skeletal_mesh = True
        geo.full_body_skeletal_mesh = True
        geo.overwrite_existing_assets = True
        unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(character, geo)
        log("geometry export done")
    finally:
        if mh.is_object_added_for_editing(character):
            mh.remove_object_to_edit(character)
    unreal.EditorAssetLibrary.save_directory(STORAGE)
    log("STAGE2 DONE")


try:
    run()
except Exception as e:
    unreal.log_error(f"[TWIN] STAGE2 FAILED: {e}")
