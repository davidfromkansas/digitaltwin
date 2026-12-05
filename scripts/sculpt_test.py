"""Test landmark sculpt on an unrigged copy of the stable fit; baseline David untouched."""
import unreal, os, json
ST = "/Game/Twin"; OUT = "C:/Users/Administrator/repos/metahuman-twin/export/diag2"
def log(m): unreal.log(f"[TWIN] {m}")
mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
EDITS = json.load(open("C:/Users/Administrator/repos/metahuman-twin/scripts/sculpt_edits.json"))
tag = EDITS["tag"]; name = f"DiagChar_{tag}"; cpath = f"{ST}/Diag/{name}"
if unreal.EditorAssetLibrary.does_asset_exist(cpath): unreal.EditorAssetLibrary.delete_asset(cpath)
ch = tools.create_asset(name, f"{ST}/Diag", unreal.MetaHumanCharacter, unreal.new_object(type=unreal.MetaHumanCharacterFactoryNew))
mh.try_add_object_to_edit(ch)
try:
    p = unreal.ImportFromIdentityParams(); p.use_eye_meshes = False; p.use_teeth_mesh = True; p.use_metric_scale = True
    log(f"import {mh.import_from_identity(ch, unreal.load_asset(ST + '/DavidIdentity'), p)}")
    before = mh.get_face_landmarks(ch)
    idx = [int(k) for k in EDITS["deltas"]]; d = [unreal.Vector(*EDITS["deltas"][str(k)]) for k in idx]
    mh.translate_face_landmarks(ch, idx, d); mh.commit_face_state(ch)
    after = mh.get_face_landmarks(ch)
    for k in idx: log(f"lm {k}: {before[k].z:.2f}->{after[k].z:.2f} x {before[k].x:.2f}->{after[k].x:.2f}")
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
            log(f"fbx -> {unreal.Exporter.run_asset_export_task(t)}")
finally:
    mh.remove_object_to_edit(ch)
log("SCULPT DONE")
