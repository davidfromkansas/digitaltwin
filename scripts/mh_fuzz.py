"""Peach fuzz test on the fit54u review head: spawn a groom actor "GroomFuzz" holding a stock MetaHuman peach-fuzz groom (args scripts/_fuzz.json {"groom": path, "name": binding name, "mat": material path or null, "remove": bool}),
attached to GroomHead like our other grooms, bound with the binding made by mh_stock_groom.py step "create". Stock assets are not edited. -> export/take6_groom/mh_fuzz.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_fuzz.json")); ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); AC = {x.get_actor_label(): x for x in ess.get_all_level_actors()}
    if "GroomFuzz" in AC: AC["GroomFuzz"].destroy_actor()
    if not A.get("remove"):
        g = ess.spawn_actor_from_object(unreal.load_asset(A["groom"]), unreal.Vector(0, 0, 0)); g.set_actor_label("GroomFuzz"); sk = AC["GroomHead"].skeletal_mesh_component; c = g.get_component_by_class(unreal.GroomComponent)
        g.root_component.attach_to_component(sk, "head", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        g.set_actor_transform(AC["GroomLashes"].get_actor_transform(), False, False); c.set_editor_property("binding_asset", unreal.load_asset(f"/Game/Twin6Groom/MHStock/{A['name']}_Binding"))
        out["mats0"] = [c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
        if A.get("mat"):
            for i in range(c.get_num_materials()): c.set_material(i, unreal.load_asset(A["mat"]))
        out["binding"] = c.get_editor_property("binding_asset").get_name(); o, e = g.get_actor_bounds(False); out["bounds"] = [[round(v, 1) for v in (o.x, o.y, o.z)], [round(v, 1) for v in (e.x, e.y, e.z)]]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_fuzz.json", "w"), indent=1)
