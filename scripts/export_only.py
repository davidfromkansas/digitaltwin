import unreal
STORAGE = "/Game/Twin"
EXPORT_DIR = "C:/Users/Administrator/repos/metahuman-twin/export"
def log(m): unreal.log(f"[TWIN] {m}")
def run():
    character = unreal.load_asset(f"{STORAGE}/David")
    mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(character)
    if not mh.is_object_added_for_editing(character):
        mh.try_add_object_to_edit(character)
    try:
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
        import os
        out = "C:/Users/Administrator/repos/metahuman-twin/export/fbx"
        os.makedirs(out, exist_ok=True)
        for name in ("David_Head", "David_Body"):
            t = unreal.AssetExportTask()
            t.object = unreal.load_asset(f"{STORAGE}/Export/{name}")
            t.filename = f"{out}/{name}.fbx"
            t.automated = True; t.prompt = False; t.replace_identical = True
            o = unreal.FbxExportOption(); o.export_morph_targets = True; o.level_of_detail = False
            t.options = o
            log(f"fbx {name}: {unreal.Exporter.run_asset_export_task(t)}")
    finally:
        if mh.is_object_added_for_editing(character):
            mh.remove_object_to_edit(character)
    log("EXPORT DONE")
try:
    run()
except Exception as e:
    unreal.log_error(f"[TWIN] EXPORT FAILED: {e}")
