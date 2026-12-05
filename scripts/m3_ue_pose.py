"""Pose the exported face mesh in Unreal through its own RigLogic post-process AnimBP and take screenshots.
Run in editor repeatedly; POSE / SHOT are read from the file scripts/_ue_pose_args.json."""
import unreal, json, os
R = "C:/Users/Administrator/repos/metahuman-twin"
A = json.load(open(f"{R}/scripts/_ue_pose_args.json"))
L = lambda *a: unreal.log("[UEPOSE] " + " ".join(str(x) for x in a))
eal = unreal.EditorAssetLibrary; S = "/Game/Twin6L2/PoseTest"
mesh = unreal.load_asset(A["mesh"]); skel = mesh.get_editor_property("skeleton")
ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actor = next((a for a in ess.get_all_level_actors() if a.get_actor_label() == "M3PoseActor"), None)
if actor is None:
    actor = ess.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0)); actor.set_actor_label("M3PoseActor")
c = actor.skeletal_mesh_component
if c.get_skeletal_mesh_asset() != mesh:
    c.set_skeletal_mesh_asset(mesh)
pp = unreal.load_asset("/MetaHumanCharacter/Face/ABP_Face_PostProcess")
try:
    c.set_override_post_process_anim_bp(pp.generated_class()); L("override pp ok")
except Exception as e:
    L("override failed", e); mesh.set_editor_property("post_process_anim_blueprint", pp.generated_class())
name = "AS_" + A["tag"]; path = f"{S}/{name}"
if eal.does_asset_exist(path): eal.delete_asset(path)
f = unreal.AnimSequenceFactory(); f.set_editor_property("target_skeleton", skel)
seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, S, unreal.AnimSequence, f)
al = unreal.AnimationLibrary
for k, v in A["controls"].items():
    n = k.replace(".", "_"); al.add_curve(seq, n, unreal.RawCurveTrackTypes.RCT_FLOAT, False)
    al.add_float_curve_key(seq, n, 0.0, float(v)); al.add_float_curve_key(seq, n, 1.0, float(v))
c.set_update_animation_in_editor(True); c.set_component_tick_enabled(True); c.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
c.set_animation(seq); c.play_animation(seq, True)
L("posed", A["tag"], len(A["controls"]), "bounds", actor.get_actor_bounds(False))
c.set_forced_lod(1); actor.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=A.get("actor_yaw", 0)), False)
