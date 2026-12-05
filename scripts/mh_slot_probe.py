"""Probe: list the review head's slot materials; args scripts/_slot_probe.json {"set": {"slot": "asset path"}} overrides slots (component only). -> export/take6_groom/mh_slot_probe.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_slot_probe.json")); h = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "GroomHead").skeletal_mesh_component; sl = [str(s) for s in h.get_material_slot_names()]
    for k, v in (A.get("set") or {}).items(): h.set_material(sl.index(k), unreal.load_asset(v))
    out["slots"] = {s: (h.get_material(i).get_path_name() if h.get_material(i) else None) for i, s in enumerate(sl)}
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_slot_probe.json", "w"), indent=1)
