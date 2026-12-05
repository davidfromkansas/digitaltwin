"""Built Kelvin-base actor: which lashes show (level only). args scripts/_bml.json {"stock": true, "length_scale": 0.6} = Kelvin's stock strand lashes (optionally shortened from the tip), ours hidden; {"stock": false} = our short set. -> export/take6_groom/mh_bm_lash.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_bml.json")); ac = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; st = bool(A.get("stock"))
    c = next(q for q in ac["BuiltMH"].get_components_by_class(unreal.GroomComponent) if q.get_name() == "Eyelashes"); c.set_visibility(st, False)
    ls = A.get("length_scale", 1.0); c.set_hair_length_scale_enable(ls < 1.0); c.set_hair_length_scale(ls); out["scale_on"] = c.get_is_hair_length_scale_enabled()
    if "BuiltLashes" in ac: ac["BuiltLashes"].get_component_by_class(unreal.GroomComponent).set_visibility(not st, False)
    out["stock"] = st
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_bm_lash.json", "w"))
