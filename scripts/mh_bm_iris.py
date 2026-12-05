"""Built Kelvin-base actor "BuiltMH": scalar overrides on the stock eyeball materials (level only, dynamic instances). args scripts/_bmi.json {"scalar": {...}} -> export/take6_groom/mh_bm_iris.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_bmi.json")); a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "BuiltMH"); f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face")
    for i, s in enumerate(f.get_material_slot_names()):
        if str(s).startswith(("eyeLeft", "eyeRight")):
            m = f.get_material(i)
            if not isinstance(m, unreal.MaterialInstanceDynamic): m = f.create_dynamic_material_instance(i, m)
            for k, v in A["scalar"].items(): m.set_scalar_parameter_value(k, v)
            out[str(s)] = m.get_name()
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_bm_iris.json", "w"))
