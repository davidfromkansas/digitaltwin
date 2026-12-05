import unreal, json
out = {}
try:
    g = unreal.load_asset("/Game/Twin6Groom/David_Hair")
    P = ("num_curves", "num_guides", "num_curve_vertices", "max_curve_length")
    out["groups"] = [{k: i.get_editor_property(k) for k in P} for i in g.get_editor_property("hair_groups_info")]
    a = unreal.EditorLevelLibrary.spawn_actor_from_object(g, unreal.Vector(0, 0, 0))
    out["actor"] = a.get_class().get_name()
    o, e = a.get_actor_bounds(False)
    out["groom_bounds"] = dict(origin=[round(v, 1) for v in (o.x, o.y, o.z)], ext=[round(v, 1) for v in (e.x, e.y, e.z)])
    a.destroy_actor()
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/check_groom.json", "w"), indent=1)
unreal.SystemLibrary.quit_editor()
