"""M3 take6 (L2): conform a MetaHuman Character to the scan-fitted L1 head, auto-rig it (joints + blendshapes solved for the new
shape), and export the rigged head FBX + DNA. Run inside the editor via scripts/run_in_editor.py."""
import unreal, os
TAG = "fit53"; S = "/Game/Twin6L2"; R = "C:/Users/Administrator/repos/metahuman-twin"
SRC = f"{R}/export/take6_l1/David6_{TAG}_Head.fbx"; OUT = f"{R}/export/take6_l2"
def log(m): unreal.log(f"[TWIN6R] {m}")
def run():
    eal = unreal.EditorAssetLibrary
    def imp(name):
        t = unreal.AssetImportTask(); t.filename = f"{OUT}/{name}_{TAG}.fbx"; t.destination_path = f"{S}/Tmpl_{TAG}"; t.destination_name = f"{name}_{TAG}"
        t.automated = True; t.replace_existing = True; t.save = True
        ui = unreal.FbxImportUI(); ui.import_mesh = True; ui.import_as_skeletal = False; ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        ui.import_materials = False; ui.import_textures = False; ui.import_animations = False
        sm = ui.static_mesh_import_data; sm.set_editor_property("combine_meshes", True); sm.set_editor_property("auto_generate_collision", False)
        sm.set_editor_property("remove_degenerates", False); sm.set_editor_property("build_nanite", False); t.options = ui
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        a = unreal.load_asset(f"{S}/Tmpl_{TAG}/{name}_{TAG}"); log(f"imported {name}: {type(a).__name__} verts={a.get_num_vertices(0) if a else None}"); return a
    headm = imp("TmplHead")
    eyeL = imp("TmplEyePosX"); eyeR = imp("TmplEyeNegX"); teeth = imp("TmplTeeth")  # character's left is +X
    if not headm: raise RuntimeError("template head import failed")
    cpath = f"{S}/David6_{TAG}"
    if not eal.does_asset_exist(cpath): eal.duplicate_asset("/Game/Twin/David", cpath)
    ch = unreal.load_asset(cpath); mh = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(ch)
    if not mh.is_object_added_for_editing(ch) and not mh.try_add_object_to_edit(ch): raise RuntimeError("cannot open for edit")
    try:
        try: mh.remove_face_rig(ch)
        except Exception as e: log(f"remove_face_rig: {e}")
        p = unreal.ImportFromTemplateParams(); p.use_eye_meshes = False; p.use_teeth_mesh = False; p.match_vertices_by_u_vs = True
        p.alignment_options = unreal.MetaHumanAlignmentOptions.NONE
        p.isolate_head_from_body = False; p.use_eye_meshes = True; p.use_teeth_mesh = True
        r = mh.import_from_template(ch, headm, eyeL, eyeR, teeth, p); log(f"import_from_template with eyes+teeth: {r}")
        if r != unreal.ImportErrorCode.SUCCESS:
            p.use_teeth_mesh = False; r = mh.import_from_template(ch, headm, eyeL, eyeR, None, p); log(f"import_from_template with eyes: {r}")
        if r != unreal.ImportErrorCode.SUCCESS:
            p.use_eye_meshes = False; r = mh.import_from_template(ch, headm, None, None, None, p); log(f"import_from_template head only: {r}")
        if r != unreal.ImportErrorCode.SUCCESS: raise RuntimeError(f"import_from_template: {r}")
        mh.commit_face_state(ch)
        rig = unreal.MetaHumanCharacterAutoRiggingRequestParams(); rig.blocking = True; rig.report_progress = False
        rig.rig_type = unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
        mh.request_auto_rigging(ch, rig); log("rigged"); eal.save_loaded_asset(ch)
        geo = unreal.MetaHumanGeometryExportParams(); geo.project_path = f"{S}/Export_{TAG}"
        geo.head_skeletal_mesh = True; geo.body_skeletal_mesh = False; geo.full_body_skeletal_mesh = False; geo.overwrite_existing_assets = True
        unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(ch, geo)
        for ap in eal.list_assets(f"{S}/Export_{TAG}", recursive=True):
            a = unreal.load_asset(ap.split(".")[0])
            if isinstance(a, unreal.SkeletalMesh):
                e = unreal.AssetExportTask(); e.object = a; e.filename = f"{OUT}/David6_{TAG}_Rig_UE.fbx"; e.automated = True; e.prompt = False; e.replace_identical = True
                o = unreal.FbxExportOption(); o.export_morph_targets = True; o.level_of_detail = False; e.options = o
                log(f"fbx {ap} -> {unreal.Exporter.run_asset_export_task(e)}")
        d = unreal.MetaHumanDNAExportParams(); d.external_path = f"{OUT}/dna_{TAG}"; d.dna_head = True; d.dna_body = False
        os.makedirs(d.external_path, exist_ok=True); unreal.MetaHumanCharacterExportBlueprintLibrary.export_dna(ch, d); log(f"dna -> {os.listdir(d.external_path)}")
    finally:
        if mh.is_object_added_for_editing(ch): mh.remove_object_to_edit(ch)
    unreal.EditorAssetLibrary.save_directory(S)
try: run(); log("RIG_DONE")
except Exception as ex: unreal.log_error(f"[TWIN6R] FAILED: {ex}")
