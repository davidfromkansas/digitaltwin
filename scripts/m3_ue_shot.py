import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; A = json.load(open(f"{R}/scripts/_ue_pose_args.json"))
ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if A.get("out"):
    cam = next((a for a in ess.get_all_level_actors() if a.get_actor_label() == "M3Cam"), None)
    if cam is None:
        cam = ess.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0)); cam.set_actor_label("M3Cam")
    cam.set_actor_location_and_rotation(unreal.Vector(*A["cam"]), unreal.Rotator(roll=0, pitch=0, yaw=A["yaw"]), False, False)
    cc = cam.camera_component; cc.set_field_of_view(A.get("fov", 12)); cc.set_editor_property("constrain_aspect_ratio", False)
    unreal.AutomationLibrary.take_high_res_screenshot(1000, 1000, A["out"], camera=cam)
if A.get("bones"):
    actor = next(a for a in ess.get_all_level_actors() if a.get_actor_label() == "M3PoseActor"); c = actor.skeletal_mesh_component
    o = {}
    for i in range(c.get_num_bones()):
        n = str(c.get_bone_name(i)); t = c.get_socket_transform(n, unreal.RelativeTransformSpace.RTS_COMPONENT).translation; o[n] = [t.x, t.y, t.z]
    json.dump(o, open(A["bones"], "w"))
    pp = c.get_post_process_instance()
    cv = {str(n): pp.get_curve_value(n) for n in pp.get_active_curve_names(unreal.AnimCurveType.MORPH_TARGET_CURVE)}
    json.dump({k: round(v, 4) for k, v in cv.items() if abs(v) > 1e-4}, open(A["bones"].replace("bones_", "morphs_"), "w"))
