"""M3 take6 (L2): load an edited head DNA (e.g. the smile correction from gates/rl_smilefix.py) into a copy of the rigged
MetaHuman Character and re-export the rigged head FBX + DNA, so the gate runs on one version. Run via scripts/run_in_editor.py."""
import unreal, os
SRC_TAG = "fit54t"; TAG = "fit54u"; S = "/Game/Twin6L2"; R = "C:/Users/Administrator/repos/metahuman-twin"
DNA = f"{R}/export/take6_l2/dna_{TAG}/David6_{TAG}_Head.dna"; OUT = f"{R}/export/take6_l2"
def log(m): unreal.log(f"[TWIN6D] {m}")
def run():
    eal = unreal.EditorAssetLibrary; cpath = f"{S}/David6_{TAG}"
    if not eal.does_asset_exist(cpath): eal.duplicate_asset(f"{S}/David6_{SRC_TAG}", cpath)
    ch = unreal.load_asset(cpath); mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(ch)
    if not mh.is_object_added_for_editing(ch) and not mh.try_add_object_to_edit(ch): raise RuntimeError("cannot open for edit")
    try:
        p = unreal.ImportFromDNAParams(); p.import_whole_rig = True; p.isolate_head_from_body = False; p.alignment_options = unreal.MetaHumanAlignmentOptions.NONE
        r = mh.import_from_face_dna(ch, DNA, p); log(f"import_from_face_dna whole rig: {r}")
        if r != unreal.ImportErrorCode.SUCCESS: raise RuntimeError(f"import_from_face_dna: {r}")
        eal.save_loaded_asset(ch)
        geo = unreal.MetaHumanGeometryExportParams(); geo.project_path = f"{S}/Export_{TAG}"
        geo.head_skeletal_mesh = True; geo.body_skeletal_mesh = False; geo.full_body_skeletal_mesh = False; geo.overwrite_existing_assets = True
        unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(ch, geo)
        for ap in eal.list_assets(f"{S}/Export_{TAG}", recursive=True):
            a = unreal.load_asset(ap.split(".")[0])
            if isinstance(a, unreal.SkeletalMesh):
                e = unreal.AssetExportTask(); e.object = a; e.filename = f"{OUT}/David6_{TAG}_Rig_UE.fbx"; e.automated = True; e.prompt = False; e.replace_identical = True
                o = unreal.FbxExportOption(); o.export_morph_targets = True; o.level_of_detail = False; e.options = o
                log(f"fbx {ap} -> {unreal.Exporter.run_asset_export_task(e)}")
        d = unreal.MetaHumanDNAExportParams(); d.external_path = f"{OUT}/dna_{TAG}_ue"; d.dna_head = True; d.dna_body = False
        os.makedirs(d.external_path, exist_ok=True); unreal.MetaHumanCharacterExportBlueprintLibrary.export_dna(ch, d); log(f"dna -> {os.listdir(d.external_path)}")
    finally:
        if mh.is_object_added_for_editing(ch): mh.remove_object_to_edit(ch)
    unreal.EditorAssetLibrary.save_directory(S)
try: run(); log("DNA_DONE")
except Exception as ex: unreal.log_error(f"[TWIN6D] FAILED: {ex}")
