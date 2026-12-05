"""Spawn the built Kelvin-base MetaHuman (BP_KelvinDavid) in the review level as "BuiltMH" at x=150 (replacing any earlier one and the preset preview). args scripts/_kds.json {"hide": ["Beard", ...]} -> export/take6_groom/mh_kd_spawn.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_kds.json")); ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for x in ess.get_all_level_actors():
        if x.get_actor_label() in ("PresetMH", "BuiltMH"): x.destroy_actor()
    bp = unreal.load_asset(A.get("bp", "/Game/TwinPreset/Built/KelvinDavid/BP_KelvinDavid")); a = ess.spawn_actor_from_object(bp, unreal.Vector(150, 0, 0)); a.set_actor_label("BuiltMH")
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        m = c.get_skeletal_mesh_asset(); out["skm_" + c.get_name()] = m.get_path_name() if m else None
        if c.get_name() == "Face":
            out["eyes"] = [[getattr(c.get_socket_location(b), k) for k in "xyz"] for b in ("FACIAL_L_Eye", "FACIAL_R_Eye")]; out["mats"] = [f"{s}={c.get_material(i).get_name() if c.get_material(i) else None}" for i, s in enumerate(c.get_material_slot_names())]
    for c in a.get_components_by_class(unreal.GroomComponent):
        g = c.get_editor_property("groom_asset"); out["groom_" + c.get_name()] = g.get_name() if g else None
        if c.get_name() in A.get("hide", []): c.set_visibility(False, False)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_kd_spawn.json", "w"), indent=1)
