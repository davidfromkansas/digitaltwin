"""Stock MetaHuman groom on the fit54u review head (experiment; stock assets are not edited): bind a plugin groom to our head through the plugin's groom source head, then put it on one of our groom actors.
args scripts/_stock_groom.json {"step": "create"|"assign", "groom": "<asset path>", "name": "MHLash_S_Sparse", "src": "SKM_Groom_Head_Legacy02", "actor": "GroomLashes"}; two runs, as with our own bindings.
"assign" with "restore": true puts our own groom + binding (args "own": "David_Lashes") back. -> export/take6_groom/mh_stock_groom.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_stock_groom.json")); eal = unreal.EditorAssetLibrary; P = f"/Game/Twin6Groom/MHStock/{A.get('name', 'x')}_Binding"
    if A["step"] == "create":
        g = unreal.load_asset(A["groom"]); skm = unreal.load_asset("/Game/Twin6L2/Export_fit54u/David6_fit54u_Head"); src = unreal.load_asset("/MetaHumanCharacter/Optional/Grooms/GroomMesh/" + A.get("src", "SKM_Groom_Head_Legacy02"))
        if eal.does_asset_exist(P): eal.delete_asset(P)
        b = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(P, g, skm, 100, src, 0); out["binding"] = b.get_path_name() if b else None
        if b: eal.save_asset(b.get_path_name())
    else:
        AC = {x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; h, ga = AC["GroomHead"], AC[A.get("actor", "GroomLashes")]; c = ga.get_component_by_class(unreal.GroomComponent)
        if A.get("restore"): g = unreal.load_asset(f"/Game/Twin6Groom/{A['own']}"); b = unreal.load_asset(f"/Game/Twin6Groom/{A['own']}_Binding")
        else: g = unreal.load_asset(A["groom"]); b = unreal.load_asset(P)
        c.set_editor_property("binding_asset", None); c.set_groom_asset(g); c.set_editor_property("binding_asset", b); ga.set_is_temporarily_hidden_in_editor(False)
        out["groom"] = c.get_editor_property("groom_asset").get_name(); out["binding"] = c.get_editor_property("binding_asset").get_name(); out["mats"] = [c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
        out["xf"] = str(ga.get_actor_transform())
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_stock_groom.json", "w"), indent=1)
