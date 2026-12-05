"""Eye-layer on/off for the gates on the built Kelvin-base actor "BuiltMH" (level only). Reads scripts/eye_params.json like groom_ue_eyes.py but only honours {"off": true} on "shadow" (eyeshell slot), "tear" (eyeEdge slot) and "lash" (BuiltLashes + stock Eyelashes groom + lash cards slot); otherwise the eyeballs, lid shadow and tear line take David's tuned instances from the twin (/Game/Twin6Groom/MI_David_eyeL|eyeR|shadow|tear, made by groom_ue_eyes.py); env-free switch: scripts/_bm_eyes.json {"stock": true} keeps what MetaHuman built. -> export/take6_groom/mh_bm_eyes.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/eye_params.json")); off = lambda k: bool(A.get(k, {}).get("off")); ac = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; a = ac["BuiltMH"]
    f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face"); hide = unreal.load_asset("/MetaHumanCharacter/Materials/M_Hide"); sm = f.get_skeletal_mesh_asset(); S = [str(m.material_slot_name) for m in sm.materials]; import os; stock = os.path.exists(f"{R}/scripts/_bm_eyes.json") and json.load(open(f"{R}/scripts/_bm_eyes.json")).get("stock"); dv = lambda k, i: sm.materials[i].material_interface if stock else unreal.load_asset(f"/Game/Twin6Groom/MI_David_{k}")
    for k, pre in (("shadow", "eyeshell"), ("tear", "eyeEdge"), ("eyeL", "eyeLeft"), ("eyeR", "eyeRight")):
        for i, s in enumerate(S):
            if s.startswith(pre):
                f.set_material(i, hide if off(k) else dv(k, i)); out[s] = f.get_material(i).get_name()
                if stock and not off(k) and os.path.exists(f"{R}/scripts/_bmi.json"):      # overrides on the stock eye materials survive the reset: "scalar" = eyeballs (mh_bm_iris.py), "shadow" = lid shadow
                    ov = json.load(open(f"{R}/scripts/_bmi.json")).get("scalar" if k in ("eyeL", "eyeR") else k, {})
                    if ov: m = f.create_dynamic_material_instance(i, f.get_material(i)); [m.set_scalar_parameter_value(n, v) for n, v in ov.items()]
                    if stock and not off(k) and k in ("eyeL", "eyeR") and os.path.exists(f"{R}/scripts/_bmi.json"):      # "vector": colour overrides on the eyeballs
                        m = f.get_material(i); m = m if isinstance(m, unreal.MaterialInstanceDynamic) else f.create_dynamic_material_instance(i, m); [m.set_vector_parameter_value(n, unreal.LinearColor(*v)) for n, v in json.load(open(f"{R}/scripts/_bmi.json")).get("vector", {}).items()]; [m.set_texture_parameter_value(n, unreal.load_asset(v.replace("{S}", "L" if k == "eyeL" else "R"))) for n, v in json.load(open(f"{R}/scripts/_bmi.json")).get("tex", {}).items()]      # "tex": texture overrides, {S} = L or R
    if "BuiltLashes" in ac: ac["BuiltLashes"].get_component_by_class(unreal.GroomComponent).set_visibility(not off("lash"), False); out["lash_visible"] = not off("lash")
    if os.path.exists(f"{R}/scripts/_bml.json") and json.load(open(f"{R}/scripts/_bml.json")).get("stock"):      # stock strand lashes are the shown set: toggle those
        next(q for q in a.get_components_by_class(unreal.GroomComponent) if q.get_name() == "Eyelashes").set_visibility(not off("lash"), False); out["stock_lash_visible"] = not off("lash")
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_bm_eyes.json", "w"))
