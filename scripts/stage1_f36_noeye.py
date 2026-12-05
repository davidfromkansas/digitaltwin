"""Stage 1: ingest David's Live Link Face take and build a conformed MetaHuman Identity."""
import os
import sys
import unreal

PLUGIN_PY = os.path.join(unreal.Paths.engine_plugins_dir(), "MetaHuman/MetaHumanAnimator/Content/Python")
sys.path.append(PLUGIN_PY)
import create_capture_data
import utility_functions_MH

TAKE_ROOT = "C:/Users/Administrator/repos/metahuman-twin/takes"
STORAGE = "/Game/Twin"
FRONT_FRAME = 36
SIDE_FRAMES = [75, 150]


def log(msg):
    unreal.log(f"[TWIN] {msg}")


def track_frame(identity, pose, capture_data, frame_number, front):
    frame, _ = pose.add_new_promoted_frame()
    frame.is_front_view = front
    frame.set_navigation_locked(True)
    frame.frame_number = frame_number
    if not unreal.PromotedFrameUtils.initialize_contour_data_for_footage_frame(pose, frame):
        raise RuntimeError(f"contour init failed for frame {frame_number}")
    cam = pose.get_editor_property("camera")
    image_path = unreal.PromotedFrameUtils.get_image_path_for_frame(capture_data, cam, frame_number, True, pose.timecode_alignment)
    depth_path = unreal.PromotedFrameUtils.get_image_path_for_frame(capture_data, cam, frame_number, False, pose.timecode_alignment)
    size, samples = unreal.PromotedFrameUtils.get_promoted_frame_as_pixel_array_from_disk(image_path)
    if size.x <= 0:
        raise RuntimeError(f"no image for frame {frame_number}: {image_path}")
    identity.start_frame_tracking_pipeline(samples, size.x, size.y, depth_path, pose, frame, False)
    log(f"tracked frame {frame_number} (front={front})")


def run():
    cds = create_capture_data.import_take_data_for_specified_device(TAKE_ROOT, True, STORAGE + "/")
    log(f"capture data: {cds}")
    if not cds:
        raise RuntimeError("take ingest produced no capture data")
    capture_data = unreal.load_asset(cds[0])

    identity = utility_functions_MH.create_or_recreate_asset(
        "DavidIdentity", STORAGE, unreal.MetaHumanIdentity, unreal.MetaHumanIdentityFactoryNew())
    identity.set_blocking_processing(True)
    log(f"service login: {identity.is_logged_in_to_service()}")
    face = identity.get_or_create_part_of_class(unreal.MetaHumanIdentityFace)
    pose = unreal.new_object(type=unreal.MetaHumanIdentityPose, outer=face)
    face.add_pose_of_type(unreal.IdentityPoseType.NEUTRAL, pose)
    pose.set_capture_data(capture_data)
    pose.fit_eyes = False
    pose.load_default_tracker()

    track_frame(identity, pose, capture_data, FRONT_FRAME, True)
    for f in SIDE_FRAMES:
        track_frame(identity, pose, capture_data, f, False)

    if not unreal.MetaHumanIdentity.handle_error(face.conform(), True):
        raise RuntimeError("face conform failed")
    log("face conformed")
    unreal.EditorAssetLibrary.save_directory(STORAGE)
    log("STAGE1 DONE")


try:
    run()
except Exception as e:
    unreal.log_error(f"[TWIN] STAGE1 FAILED: {e}")
