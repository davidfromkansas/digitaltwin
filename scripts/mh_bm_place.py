"""Swap which character stands in the review spot (level only). args scripts/_bmp.json {"review": true}: built Kelvin-base actor "BuiltMH" moved so its eyes sit where the twin's are (same lights and cameras as every twin render), twin head and its grooms hidden. {"review": false}: built actor back to x=150, twin shown. -> export/take6_groom/mh_bm_place.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_bmp.json")); ac = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; a = ac["BuiltMH"]; rv = bool(A.get("review"))
    a.set_actor_location(unreal.Vector(0, 0, 0) if rv else unreal.Vector(150, 0, 0), False, False)
    if rv:
        f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face"); c = ac["GroomHead"].skeletal_mesh_component
        d = [(c.get_socket_location(b) - f.get_socket_location(b)) for b in ("FACIAL_L_Eye", "FACIAL_R_Eye")]; a.set_actor_location((d[0] + d[1]) * 0.5, False, False)
    out["loc"] = str(a.get_actor_location()); out["twin"] = []
    for k, x in ac.items():
        if k == "GroomHead" or (k.startswith("Groom") and x.get_component_by_class(unreal.GroomComponent)): x.set_is_temporarily_hidden_in_editor(rv); out["twin"].append(k)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_bm_place.json", "w"))
