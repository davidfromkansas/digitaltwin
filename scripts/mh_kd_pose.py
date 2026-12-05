"""Pose the GroomHead actor in the open level through the face post-process AnimBP (RigLogic), as m3_ue_pose.py does for M3PoseActor. Component-level only: the fit54t mesh asset is not edited.
Args: scripts/_groom_pose_args.json {tag, controls:{"CTRL_expressions.jawOpen":1}}; empty controls returns to neutral."""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; A = json.load(open(f"{R}/scripts/_groom_pose_args.json")); out = {}
try:
    eal = unreal.EditorAssetLibrary; S = "/Game/Twin6Groom/Pose"
    actor = next(a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == "BuiltMH"); c = next(q for q in actor.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face")
    mesh = c.get_skeletal_mesh_asset(); skel = mesh.get_editor_property("skeleton"); pp = unreal.load_asset("/MetaHumanCharacter/Face/ABP_Face_PostProcess")
    c.set_override_post_process_anim_bp(pp.generated_class())
    name = "AS_" + A["tag"]; path = f"{S}/{name}"
    if eal.does_asset_exist(path): eal.delete_asset(path)
    f = unreal.AnimSequenceFactory(); f.set_editor_property("target_skeleton", skel); seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, S, unreal.AnimSequence, f); al = unreal.AnimationLibrary
    for k, v in A["controls"].items():
        n = k.replace(".", "_"); al.add_curve(seq, n, unreal.RawCurveTrackTypes.RCT_FLOAT, False); al.add_float_curve_key(seq, n, 0.0, float(v)); al.add_float_curve_key(seq, n, 1.0, float(v))
    c.set_update_animation_in_editor(True); c.set_component_tick_enabled(True); c.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); c.set_animation(seq); c.play_animation(seq, True); c.set_forced_lod(A.get("lod", 0)); out["posed"] = A["tag"]; out["mesh"] = mesh.get_path_name()
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_pose_built.json", "w"))
