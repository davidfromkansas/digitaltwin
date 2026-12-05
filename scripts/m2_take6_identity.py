"""M2 Shape (L1) on MySlate_6: ingest take, solve Identity (fit_eyes=True & False), export L1 FBXs."""
import os, sys, unreal

PLUGIN_PY = os.path.join(unreal.Paths.engine_plugins_dir(), "MetaHuman/MetaHumanAnimator/Content/Python")
if PLUGIN_PY not in sys.path:
    sys.path.append(PLUGIN_PY)
import create_capture_data
import utility_functions_MH

TAKE_ROOT = "C:/Users/Administrator/repos/metahuman-twin/takes_6"
STORAGE = "/Game/Twin6c"
OUT_DIR = "C:/Users/Administrator/repos/metahuman-twin/export/take6_l1"
os.makedirs(OUT_DIR, exist_ok=True)
FRONT_FRAME = 65
SIDE_FRAMES = [265, 495]
VARIANTS = [("T_18", False, 18, [], None), ("T_150", False, 150, [], None), ("T_408", False, 408, [], None)]


def log(msg):
    unreal.log(f"[TWIN6] {msg}")


def track_frame(identity, pose, capture_data, frame_number, front):
    frame, _ = pose.add_new_promoted_frame()
    frame.is_front_view = front
    frame.set_navigation_locked(True)
    frame.frame_number = frame_number
    cam = pose.get_editor_property("camera")
    image_path = unreal.PromotedFrameUtils.get_image_path_for_frame(capture_data, cam, frame_number, True, pose.timecode_alignment)
    depth_path = unreal.PromotedFrameUtils.get_image_path_for_frame(capture_data, cam, frame_number, False, pose.timecode_alignment)
    log(f"frame {frame_number}: cam='{cam}' img='{image_path}' depth='{depth_path}'")
    if not unreal.PromotedFrameUtils.initialize_contour_data_for_footage_frame(pose, frame):
        raise RuntimeError(f"contour init failed for frame {frame_number} (cam='{cam}', img='{image_path}')")
    size, samples = unreal.PromotedFrameUtils.get_promoted_frame_as_pixel_array_from_disk(image_path)
    if size.x <= 0:
        raise RuntimeError(f"no image for frame {frame_number}: {image_path}")
    identity.start_frame_tracking_pipeline(samples, size.x, size.y, depth_path, pose, frame, False)
    log(f"tracked frame {frame_number} (front={front})")


def solve_variant(capture_data, name, fit_eyes):
    log(f"=== Solving {name} (fit_eyes={fit_eyes}) ===")
    identity = utility_functions_MH.create_or_recreate_asset(
        name, STORAGE, unreal.MetaHumanIdentity, unreal.MetaHumanIdentityFactoryNew())
    identity.set_blocking_processing(True)
    face = identity.get_or_create_part_of_class(unreal.MetaHumanIdentityFace)
    pose = unreal.new_object(type=unreal.MetaHumanIdentityPose, outer=face)
    face.add_pose_of_type(unreal.IdentityPoseType.NEUTRAL, pose)
    pose.set_capture_data(capture_data)
    pose.fit_eyes = fit_eyes
    pose.load_default_tracker()

    track_frame(identity, pose, capture_data, FRONT_FRAME, True)
    for f in SIDE_FRAMES:
        track_frame(identity, pose, capture_data, f, False)

    cov = getattr(face, "minimum_depth_map_face_coverage", 0.0); wid = getattr(face, "minimum_depth_map_face_width", 0.0)
    for fr in pose.promoted_frames:
        d = fr.get_editor_property("depth_map_diagnostics")
        try: warn = fr.diagnostics_indicates_processing_issue(cov, wid)
        except Exception as e: warn = f"err {e}"
        log(f"{name} frame {fr.frame_number}: face_px={d.get_editor_property('num_face_pixels')} valid_depth_px={d.get_editor_property('num_face_valid_depth_map_pixels')} width={d.get_editor_property('face_width_in_pixels'):.0f} min_cov={cov} min_wid={wid} warn={warn} active={fr.frame_contours_contain_active_data()}")
    if not unreal.MetaHumanIdentity.handle_error(face.conform(), True):
        raise RuntimeError(f"{name}: face conform failed")
    log(f"{name}: conformed OK")
    face.export_template_mesh(STORAGE + f"/L1_{name}", f"Tmpl_{name}")
    t = unreal.AssetExportTask(); t.object = unreal.load_asset(f"{STORAGE}/L1_{name}.Tmpl_{name}"); t.filename = f"{OUT_DIR}/Tmpl_{name}.fbx"
    t.automated = True; t.prompt = False; t.replace_identical = True; unreal.Exporter.run_asset_export_task(t)


def export_l1_meshes():
    paths = [p.split(".")[0] for p in unreal.EditorAssetLibrary.list_assets(STORAGE, recursive=True)
             if "/SK_DavidId6" in p and "_DNA" not in p]
    for ap in paths:
        a = unreal.load_asset(ap)
        if not isinstance(a, unreal.SkeletalMesh):
            continue
        t = unreal.AssetExportTask()
        t.object = a
        t.filename = f"{OUT_DIR}/{ap.split('/')[-1]}.fbx"
        t.automated = True; t.prompt = False; t.replace_identical = True
        o = unreal.FbxExportOption(); o.level_of_detail = False; o.collision = False
        t.options = o
        ok = unreal.Exporter.run_asset_export_task(t)
        log(f"Exported {ap} -> {t.filename} ({ok})")


def run():
    cd_path = "/Game/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/MySlate_6-CD"
    capture_data = unreal.load_asset(cd_path)
    if not capture_data:
        cds = create_capture_data.import_take_data_for_specified_device(TAKE_ROOT, True, STORAGE + "/")
        log(f"capture data: {cds}")
        capture_data = unreal.load_asset(cds[0])
    log(f"using capture data: {capture_data}")

    global FRONT_FRAME, SIDE_FRAMES
    for nm, fe, ff, sf, cdp in VARIANTS:
        FRONT_FRAME, SIDE_FRAMES = ff, sf
        try:
            solve_variant(unreal.load_asset(cdp) if cdp else capture_data, nm, fe)
        except Exception as e:
            unreal.log_error(f"[TWIN6] variant {nm} failed: {e}")

    unreal.EditorAssetLibrary.save_directory(STORAGE)
    log("M2_TAKE6_DONE")


try:
    run()
except Exception as e:
    unreal.log_error(f"[TWIN6] FAILED: {e}")
