import unreal, json
out = {}
try:
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        l = a.get_actor_label()
        if "Groom" in l:
            p = a.get_actor_location(); r = a.get_actor_rotation(); s = a.get_actor_scale3d(); o, e = a.get_actor_bounds(False)
            out[l] = [round(v, 3) for v in (p.x, p.y, p.z, r.roll, r.pitch, r.yaw, s.x, s.y, s.z, o.x, o.y, o.z, e.x, e.y, e.z)]
except Exception as ex:
    out["error"] = repr(ex)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/ue_xf.json", "w"))
