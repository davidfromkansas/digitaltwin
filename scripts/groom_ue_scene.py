"""Place the fit54t head and the strand groom together in the open editor level and screenshot four sides (run through run_in_editor.py; args in scripts/_ue_pose_args.json)."""
import unreal, json
EXP = 0.25
R = "C:/Users/Administrator/repos/metahuman-twin"; A = json.load(open(f"{R}/scripts/_ue_pose_args.json"))
ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); out = {}
def get(label, cls=None, asset=None):
    a = next((x for x in ess.get_all_level_actors() if x.get_actor_label() == label), None)
    if a is None:
        a = ess.spawn_actor_from_object(asset, unreal.Vector(0, 0, 0)) if asset else ess.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0)); a.set_actor_label(label)
    return a
try:
    if A.get("setup"):
        for x in ess.get_all_level_actors():
            if x.get_actor_label() in ("GroomHead", "GroomHair"): x.destroy_actor()
        mesh = unreal.load_asset(A["mesh"]); h = get("GroomHead", unreal.SkeletalMeshActor); h.skeletal_mesh_component.set_skeletal_mesh_asset(mesh)
        g = get("GroomHair", asset=unreal.load_asset(A["groom"])); sk = h.skeletal_mesh_component; out["bones"] = [str(n) for n in (sk.get_bone_name(i) for i in range(sk.get_num_bones())) if str(n).lower() in ("head", "neck_02", "facial_c_facialroot")]
        g.root_component.attach_to_component(sk, A.get("bone", "head"), unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)      # short scalp hair: rigid on the head bone (the binding-asset build crashes UE 5.8 on this mesh)
        out["socket"] = str(g.root_component.get_attach_socket_name()); out["parent"] = g.root_component.get_attach_parent().get_class().get_name()
        h.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=A.get("actor_yaw", 0)), False)
        for n, a in (("head", h), ("hair", g)):
            o, e = a.get_actor_bounds(False); out[n] = [[round(v, 1) for v in (o.x, o.y, o.z)], [round(v, 1) for v in (e.x, e.y, e.z)]]
        out["labels"] = sorted(x.get_actor_label() for x in ess.get_all_level_actors())[:40]
    if A.get("out"):
        cam = get("M3Cam", unreal.CameraActor); cam.set_actor_location_and_rotation(unreal.Vector(*A["cam"]), unreal.Rotator(roll=0, pitch=0, yaw=A["yaw"]), False, False)
        cc = cam.camera_component; cc.set_field_of_view(A.get("fov", 12)); cc.set_editor_property("constrain_aspect_ratio", False)
        pp = cc.get_editor_property("post_process_settings"); pp.set_editor_property("override_auto_exposure_bias", True); pp.set_editor_property("auto_exposure_bias", A.get("exp", EXP)); [pp.set_editor_property(k, v) for k, v in (("override_auto_exposure_min_brightness", True), ("override_auto_exposure_max_brightness", True), ("auto_exposure_min_brightness", 1.0), ("auto_exposure_max_brightness", 1.0))];      # exposure locked, so a lighting change is not silently compensated
        cc.set_editor_property("post_process_settings", pp); cc.set_editor_property("post_process_blend_weight", 1.0)      # the editor's auto exposure washes the skin out to L 80; the approved skin is about L 57
        unreal.AutomationLibrary.take_high_res_screenshot(1000, 1000, A["out"], camera=cam)
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_scene.json", "w"))
