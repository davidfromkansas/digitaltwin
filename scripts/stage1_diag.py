"""Controlled Identity diagnostics: A = front36+sides, B = front36 only; both fit_eyes=True. Baseline DavidIdentity untouched."""
import unreal
exec(open("C:/Users/Administrator/repos/metahuman-twin/scripts/stage1_f36.py", encoding="utf-8").read().split("def run():")[0])
CD = "/Game/Twin/MetaHumanCaptureSourceSync_0_Ingested/MySlate_1-CD"
OUT = "C:/Users/Administrator/repos/metahuman-twin/export/diag"
import os; os.makedirs(OUT, exist_ok=True)

def fbx(asset_path, fname):
    a = unreal.load_asset(asset_path)
    t = unreal.AssetExportTask(); t.object = a; t.filename = f"{OUT}/{fname}"
    t.automated = True; t.prompt = False; t.replace_identical = True
    o = unreal.FbxExportOption(); o.level_of_detail = False; o.collision = False; t.options = o
    log(f"fbx {asset_path} ({type(a).__name__}) -> {fname}: {unreal.Exporter.run_asset_export_task(t)}")

def variant(tag, sides):
    cap = unreal.load_asset(CD)
    ident = utility_functions_MH.create_or_recreate_asset(f"DavidIdentity_diag{tag}", STORAGE + "/Diag", unreal.MetaHumanIdentity, unreal.MetaHumanIdentityFactoryNew())
    ident.set_blocking_processing(True)
    face = ident.get_or_create_part_of_class(unreal.MetaHumanIdentityFace)
    pose = unreal.new_object(type=unreal.MetaHumanIdentityPose, outer=face)
    face.add_pose_of_type(unreal.IdentityPoseType.NEUTRAL, pose)
    pose.set_capture_data(cap); pose.fit_eyes = True; pose.load_default_tracker()
    track_frame(ident, pose, cap, FRONT_FRAME, True)
    for f in sides: track_frame(ident, pose, cap, f, False)
    cov = getattr(face, "minimum_depth_map_face_coverage", 0.0); wid = getattr(face, "minimum_depth_map_face_width", 0.0)
    for fr in pose.promoted_frames:
        d = fr.get_editor_property("depth_map_diagnostics")
        try: warn = fr.diagnostics_indicates_processing_issue(cov, wid)
        except Exception as e: warn = f"err {e}"
        log(f"{tag} frame {fr.frame_number}: face_px={d.get_editor_property('num_face_pixels')} valid_depth_px={d.get_editor_property('num_face_valid_depth_map_pixels')} width={d.get_editor_property('face_width_in_pixels'):.0f} warn={warn} active={fr.frame_contours_contain_active_data()}")
    err = face.conform()
    log(f"{tag} conform -> {err} has_fitted_eyes={face.get_editor_property('has_fitted_eyes')}")
    face.export_template_mesh(STORAGE + "/Diag", f"Tmpl{tag}")
    unreal.EditorAssetLibrary.save_directory(STORAGE + "/Diag")
    for p in unreal.EditorAssetLibrary.list_assets(STORAGE + "/Diag", recursive=False):
        if f"Tmpl{tag}" in p: fbx(p.split(".")[0], p.split("/")[-1].split(".")[0] + ".fbx")

for tag, sides in (("A", SIDE_FRAMES), ("B", [])):
    try: variant(tag, sides)
    except Exception as e: unreal.log_error(f"[TWIN] DIAG {tag} FAILED: {e}")
log("DIAG DONE")
