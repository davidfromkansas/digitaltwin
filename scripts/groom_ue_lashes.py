"""Spawn the strand lash groom in the open level, attach it to the head bone of GroomHead and give it the hair material (run after groom_ue_scene.py setup). Head bone only: it will not follow a blink."""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); acts = {x.get_actor_label(): x for x in ess.get_all_level_actors()}
    if "GroomLashes" in acts: acts["GroomLashes"].destroy_actor()
    g = ess.spawn_actor_from_object(unreal.load_asset("/Game/Twin6Groom/David_Lashes"), unreal.Vector(0, 0, 0)); g.set_actor_label("GroomLashes"); sk = acts["GroomHead"].skeletal_mesh_component
    g.root_component.attach_to_component(sk, "head", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    g.get_component_by_class(unreal.GroomComponent).set_material(0, unreal.load_asset("/Game/Twin6Groom/M_DavidHair"))
    o, e = g.get_actor_bounds(False); out["lashes"] = [[round(v, 1) for v in (o.x, o.y, o.z)], [round(v, 1) for v in (e.x, e.y, e.z)]]; out["socket"] = str(g.root_component.get_attach_socket_name())
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_lashes.json", "w"))
