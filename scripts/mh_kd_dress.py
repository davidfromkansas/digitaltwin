"""Preview only: dress the Kelvin-on-David-shape preview actor ("PresetMH") as David, or undo. Nothing is saved into any asset.
on : PresetMH moved onto our review head (eye sockets matched), its beard, mustache, hair and brow grooms hidden, its head skin slots given /Game/Twin6Groom/MI_DavidSkinMH (David's colour map on the MetaHuman skin shader),
     our own head mesh made invisible (its hair and brow groom actors stay, and sit on the preset since the shapes agree within 0.6 mm), our lash groom actors hidden.
off: our head and lashes visible again, PresetMH back at x=150 (its own grooms/skin come back on respawn).
args scripts/_kdd.json {"on": bool, "keep": ["Eyebrows", ...] preset grooms to leave visible} -> export/take6_groom/mh_kd_dress.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_kdd.json")); on = A["on"]; ac = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; out["labels"] = [k for k in ac if "Groom" in k or "Preset" in k]
    p, h = ac["PresetMH"], ac["GroomHead"]; hc = h.skeletal_mesh_component; hc.set_visibility(not on, False)
    for k, x in ac.items():
        if k.startswith("GroomLash"): x.set_actor_hidden_in_game(on); x.set_is_temporarily_hidden_in_editor(on)
    p.set_actor_location(unreal.Vector(150, 0, 0), False, False)
    if on:
        f = next(c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Face")
        d = sum(((hc.get_socket_location(b) - f.get_socket_location(b)) for b in ("FACIAL_L_Eye", "FACIAL_R_Eye")), unreal.Vector(0, 0, 0)) * 0.5; d = d + unreal.Vector(0, A.get("dy", 0), 0); p.set_actor_location(unreal.Vector(150, 0, 0) + d, False, False); out["shift"] = [d.x, d.y, d.z]
        m = unreal.load_asset("/Game/Twin6Groom/MI_DavidSkinMH")
        for i, n in enumerate([str(n) for n in f.get_material_slot_names()]):
            if n.startswith("head") and A.get("skin", True): f.set_material(i, m)
        for c in p.get_components_by_class(unreal.GroomComponent):
            if c.get_name() in ("Beard", "Mustache", "Hair", "Eyebrows") and c.get_name() not in A.get("keep", []): c.set_visibility(False, False)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_kd_dress.json", "w"), indent=1)
try:
    b = ac["GroomBrows"]; c = b.get_component_by_class(unreal.GroomComponent); out["brow_before"] = [c.is_visible(), b.is_hidden_ed(), str(c.get_attach_parent().get_name()) if c.get_attach_parent() else None, str(b.root_component.get_attach_parent().get_name()) if b.root_component.get_attach_parent() else None]
    c.set_visibility(True, True); b.set_actor_hidden_in_game(False); b.set_is_temporarily_hidden_in_editor(False)
    json.dump(out, open(f"{R}/export/take6_groom/mh_kd_dress.json", "w"), indent=1)
except Exception as e: print(repr(e))
