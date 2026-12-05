"""Open the jaw of GroomHead by rotating the jaw bone directly (a look at teeth and mouth interior; not a rig evaluation: the Unreal head mesh has no DNA attached, so RigLogic does not run on it).
Args: scripts/_groom_pose_args.json {deg, axis:[x,y,z]}; deg 0 = neutral."""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; A = json.load(open(f"{R}/scripts/_groom_pose_args.json")); out = {}
try:
    eal = unreal.EditorAssetLibrary; S = "/Game/Twin6Groom/Pose"; J = "FACIAL_C_Jaw"
    actor = next(a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == "GroomHead"); c = actor.skeletal_mesh_component
    c.set_forced_lod(0); c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); c.set_animation(None)
    mesh = c.get_skeletal_mesh_asset(); skel = mesh.get_editor_property("skeleton"); path = f"{S}/AS_jaw"
    if eal.does_asset_exist(path): eal.delete_asset(path)
    f = unreal.AnimSequenceFactory(); f.set_editor_property("target_skeleton", skel); seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset("AS_jaw", S, unreal.AnimSequence, f)
    pose = unreal.AnimPose(); ref = None
    try:
        ref = unreal.AnimPoseExtensions.get_reference_pose(pose, skel) if hasattr(unreal.AnimPoseExtensions, "get_reference_pose") else None
    except Exception as e: out["ref_err"] = repr(e)
    rp = unreal.AnimPoseExtensions.get_reference_pose(skel) if ref is None else ref; t = unreal.AnimPoseExtensions.get_bone_pose(rp, J, unreal.AnimPoseSpaces.LOCAL); out["ref_local"] = [str(t.translation), str(t.rotation)]
    ax = unreal.Vector(*A.get("axis", [0, 0, 1])); q = unreal.Quat.make_from_axis_angle(ax, A["deg"] * 3.14159265 / 180) if hasattr(unreal.Quat, "make_from_axis_angle") else unreal.MathLibrary.quat_make_from_axis_angle(ax, A["deg"] * 3.14159265 / 180) if hasattr(unreal.MathLibrary, "quat_make_from_axis_angle") else unreal.Rotator(*[A["deg"] * v for v in A.get("axis", [0, 0, 1])]).quaternion()
    rot = unreal.MathLibrary.multiply_quat_quat(t.rotation, q); ctl = seq.controller; ctl.set_frame_rate(unreal.FrameRate(30, 1)); ctl.set_number_of_frames(unreal.FrameNumber(1))
    ctl.add_bone_curve(J); ctl.set_bone_track_keys(J, [t.translation] * 2, [rot] * 2, [t.scale3d] * 2)
    c.set_update_animation_in_editor(True); c.set_component_tick_enabled(True); c.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    try: c.set_override_post_process_anim_bp(None); c.set_editor_property("disable_post_process_blueprint", True)      # the face post-process graph (set by groom_ue_pose.py) holds the facial joints at rest when there is no DNA
    except Exception as e: out["pp_err"] = repr(e)
    out["keys"] = str(seq.get_data_model().get_num_bone_tracks()) if hasattr(seq.get_data_model(), "get_num_bone_tracks") else "?"
    c.set_animation(seq); c.play_animation(seq, True); out["deg"] = A["deg"]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_pose.json", "w"))
