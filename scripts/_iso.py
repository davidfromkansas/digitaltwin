import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_iso.json")); on = A["on"]
    ac = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    a = ac["BuiltMH"]
    global _ISO_VIS
    if on: _ISO_VIS = {c.get_name(): c.is_visible() for c in a.get_components_by_class(unreal.GroomComponent)}
    for c in a.get_components_by_class(unreal.GroomComponent): c.set_visibility((not on) and globals().get("_ISO_VIS", {}).get(c.get_name(), False), False)
    for lb in ("BuiltHair", "BuiltBrows", "BuiltLashes"):
        if lb in ac: ac[lb].set_is_temporarily_hidden_in_editor(on)
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() != "Face": c.set_visibility(not on, False); continue
        names = [str(s) for s in c.get_material_slot_names()]; out["slots"] = names
        for i, s in enumerate(names):
            keep = s.lower().startswith(("eyeleft", "eyeright"))
            for lod in range(8): c.show_material_section(i, i, (not on) or keep, lod)
        out["eyes"] = [[getattr(c.get_socket_location(b), k) for k in "xyz"] for b in ("FACIAL_L_Eye", "FACIAL_R_Eye")]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_iso.json", "w"))
