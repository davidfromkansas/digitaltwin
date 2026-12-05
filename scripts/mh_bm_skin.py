"""Built Kelvin-base actor "BuiltMH": set parameters on the head skin material instances of the Face component (level only). args scripts/_bms.json {"scalar": {...}, "vector": {name: [r,g,b,a]}, "tex": {name: asset path}} -> export/take6_groom/mh_bm_skin.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_bms.json")); a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "BuiltMH"); f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face"); n = 0
    for i, s in enumerate(f.get_material_slot_names()):
        if str(s).startswith("head"):
            m = f.get_material(i)
            if not isinstance(m, unreal.MaterialInstanceDynamic): m = f.create_dynamic_material_instance(i, m)
            for k, v in A.get("scalar", {}).items(): m.set_scalar_parameter_value(k, v)
            for k, v in A.get("vector", {}).items(): m.set_vector_parameter_value(k, unreal.LinearColor(*v))
            for k, v in A.get("tex", {}).items(): m.set_texture_parameter_value(k, unreal.load_asset(v))
            n += 1
    out["slots"] = n
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_bm_skin.json", "w"))
