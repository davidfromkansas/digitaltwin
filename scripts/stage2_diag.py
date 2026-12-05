"""Creator-transfer diagnostic on a separate character; baseline David untouched."""
import unreal, os
ST = "/Game/Twin"; OUT = "C:/Users/Administrator/repos/metahuman-twin/export/diag2"; os.makedirs(OUT, exist_ok=True)
def log(m): unreal.log(f"[TWIN] {m}")
mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
VARIANTS = [("A_eyesOn", f"{ST}/Diag/DavidIdentity_diagA", True),
            ("A_eyesOff", f"{ST}/Diag/DavidIdentity_diagA", False),
            ("B_eyesOn", f"{ST}/Diag/DavidIdentity_diagB", True),
            ("Base_eyesOff", f"{ST}/DavidIdentity", False)]
for tag, ipath, eyes in VARIANTS:
    try:
        name = f"DiagChar_{tag}"; cpath = f"{ST}/Diag/{name}"
        if unreal.EditorAssetLibrary.does_asset_exist(cpath): unreal.EditorAssetLibrary.delete_asset(cpath)
        ch = tools.create_asset(name, f"{ST}/Diag", unreal.MetaHumanCharacter, unreal.new_object(type=unreal.MetaHumanCharacterFactoryNew))
        if not mh.try_add_object_to_edit(ch): raise RuntimeError("edit")
        try:
            p = unreal.ImportFromIdentityParams(); p.use_eye_meshes = eyes; p.use_teeth_mesh = True; p.use_metric_scale = True
            r = mh.import_from_identity(ch, unreal.load_asset(ipath), p); log(f"{tag} import -> {r}")
            lm = mh.get_face_landmarks(ch); log(f"{tag} landmarks n={len(lm)}")
            unreal.EditorAssetLibrary.save_loaded_asset(ch)
            geo = unreal.MetaHumanGeometryExportParams(); geo.project_path = f"{ST}/Diag/Exp_{tag}"
            geo.head_skeletal_mesh = True; geo.body_skeletal_mesh = False; geo.full_body_skeletal_mesh = False; geo.overwrite_existing_assets = True
            unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(ch, geo)
            for a in unreal.EditorAssetLibrary.list_assets(geo.project_path, recursive=True):
                obj = unreal.load_asset(a.split(".")[0])
                if isinstance(obj, unreal.SkeletalMesh):
                    t = unreal.AssetExportTask(); t.object = obj; t.filename = f"{OUT}/{tag}.fbx"
                    t.automated = True; t.prompt = False; t.replace_identical = True
                    o = unreal.FbxExportOption(); o.level_of_detail = False; o.export_morph_targets = False; t.options = o
                    log(f"{tag} fbx {a} -> {unreal.Exporter.run_asset_export_task(t)}")
        finally:
            mh.remove_object_to_edit(ch)
    except Exception as e:
        unreal.log_error(f"[TWIN] {tag} FAILED: {e}")
unreal.EditorAssetLibrary.save_directory(f"{ST}/Diag")
log("DIAG2 DONE")
