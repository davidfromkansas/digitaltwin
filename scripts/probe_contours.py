import unreal, json
out = {}
for n in ("Ctl_Old36", "Ctl_New65"):
    ident = unreal.load_asset(f"/Game/Twin6c/{n}")
    face = ident.get_or_create_part_of_class(unreal.MetaHumanIdentityFace)
    pose = face.find_pose_by_type(unreal.IdentityPoseType.NEUTRAL)
    fr = pose.promoted_frames[0]
    if n == "Ctl_Old36":
        unreal.log("[PC] frame attrs: " + str([a for a in dir(fr) if not a.startswith("_")]))
        unreal.log("[PC] pose attrs: " + str([a for a in dir(pose) if not a.startswith("_")]))
    try:
        cd = fr.get_frame_contour_data() if hasattr(fr, "get_frame_contour_data") else fr.get_editor_property("contour_data")
        unreal.log(f"[PC] {n} cd={cd} attrs={[a for a in dir(cd) if not a.startswith('_')]}")
        fcd = cd.get_editor_property("frame_tracking_contour_data")
        tc = fcd.get_editor_property("tracking_contours")
        res = {}
        for k in tc.keys():
            c = tc[k]
            res[str(k)] = [[p.x, p.y] for p in c.get_editor_property("dense_points")]
        out[n] = res
        unreal.log(f"[PC] {n} curves={len(res)}")
    except Exception as e:
        unreal.log_error(f"[PC] {n} err {e}")
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/gates/out_take6/contours.json", "w"))
unreal.log("[PC] DONE")
