"""M2 take6: Creator character from each conformed Identity variant -> head FBX for the M2 gate."""
import unreal, os
S = "/Game/Twin6c"; OUT = "C:/Users/Administrator/repos/metahuman-twin/export/take6_l1"
VARIANTS = [("David6_Eye", "DavidId6_FrontEye", True), ("David6_NoEye", "DavidId6_FrontOnly", False)]
def log(m): unreal.log(f"[TWIN6C] {m}")
def build(cname, iname, eyes):
    identity = unreal.load_asset(f"{S}/{iname}.{iname}")
    path = f"{S}/{cname}"
    if unreal.EditorAssetLibrary.does_asset_exist(path): character = unreal.load_asset(path)
    else: character = unreal.AssetToolsHelpers.get_asset_tools().create_asset(cname, S, unreal.MetaHumanCharacter, unreal.new_object(type=unreal.MetaHumanCharacterFactoryNew))
    mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(character)
    if not mh.is_object_added_for_editing(character) and not mh.try_add_object_to_edit(character):
        raise RuntimeError("cannot open for edit")
    try:
        try: mh.remove_face_rig(character)
        except Exception as e: log(f"remove_face_rig: {e}")
        p = unreal.ImportFromIdentityParams(); p.use_eye_meshes = eyes; p.use_teeth_mesh = True; p.use_metric_scale = True
        r = mh.import_from_identity(character, identity, p)
        if r != unreal.ImportErrorCode.SUCCESS: raise RuntimeError(f"import_from_identity: {r}")
        mh.commit_face_state(character); log(f"{cname}: conformed from {iname} eyes={eyes}")
        rig = unreal.MetaHumanCharacterAutoRiggingRequestParams(); rig.blocking = True; rig.report_progress = False
        rig.rig_type = unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
        mh.request_auto_rigging(character, rig); log(f"{cname}: rigged")
        unreal.EditorAssetLibrary.save_loaded_asset(character)
        geo = unreal.MetaHumanGeometryExportParams(); geo.project_path = f"{S}/Export_{cname}"
        geo.head_skeletal_mesh = True; geo.body_skeletal_mesh = False; geo.full_body_skeletal_mesh = False; geo.overwrite_existing_assets = True
        unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(character, geo)
        for ap in unreal.EditorAssetLibrary.list_assets(f"{S}/Export_{cname}", recursive=True):
            a = unreal.load_asset(ap.split(".")[0])
            if isinstance(a, unreal.SkeletalMesh):
                t = unreal.AssetExportTask(); t.object = a; t.filename = f"{OUT}/{cname}_Head.fbx"
                t.automated = True; t.prompt = False; t.replace_identical = True
                o = unreal.FbxExportOption(); o.export_morph_targets = True; o.level_of_detail = False; t.options = o
                log(f"{cname}: fbx {ap} -> {unreal.Exporter.run_asset_export_task(t)}")
    finally:
        if mh.is_object_added_for_editing(character): mh.remove_object_to_edit(character)
for c, i, e in VARIANTS:
    try: build(c, i, e)
    except Exception as ex: unreal.log_error(f"[TWIN6C] {c} FAILED: {ex}")
unreal.EditorAssetLibrary.save_directory(S)
log("CHAR_DONE")
