"""Dress the built Kelvin-base MetaHuman actor ("BuiltMH") as David, in the level only (built assets are not edited):
step "bind"  : bindings of our own hair and brow grooms to the built face mesh, transferred through our fit54u head (same topology) -> /Game/TwinPreset/Bind/<groom>_Built
step "assign": Kelvin's beard, mustache, hair and brows hidden; our hair and brow groom actors ("BuiltHair", "BuiltBrows") attached to its Face with those bindings and our materials; head skin's baked colour map swapped for David's (/Game/Twin6Groom/T_DavidSkin) on the component's material instance.
args scripts/_bmd.json {"step":..., "skin": true} -> export/take6_groom/mh_bm_dress.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_bmd.json")); eal = unreal.EditorAssetLibrary; SUF = A.get("suffix", "_Built"); GR = {"Hair": "David_Hair", "Brows": "David_Brows", "Lashes": "David_LashesMH"}; SRC = {"David_LashesMH": "/MetaHumanCharacter/Optional/Grooms/GroomMesh/SKM_Groom_Head_Legacy02"}; GR = {k: v for k, v in GR.items() if k in A.get("only", list(GR))}
    if A["step"] == "bind":
        skm = unreal.load_asset(A.get("skm", "/Game/TwinPreset/Built/KelvinDavid/Face/SKM_Kelvin_David_FaceMesh"))
        for k, n in GR.items():
            P = f"/Game/TwinPreset/Bind/{n}{SUF}"
            if eal.does_asset_exist(P): eal.delete_asset(P)
            b = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(P, unreal.load_asset(f"/Game/Twin6Groom/{n}"), skm, 100, unreal.load_asset(SRC.get(n, "/Game/Twin6L2/Export_fit54u/David6_fit54u_Head")), 0); out[n] = b.get_path_name() if b else None
            if b: eal.save_asset(b.get_path_name())
    else:
        ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ac = {x.get_actor_label(): x for x in ess.get_all_level_actors()}; a = ac["BuiltMH"]; f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face")
        for c in a.get_components_by_class(unreal.GroomComponent):
            if c.get_name() in A.get("hide", ["Beard", "Mustache", "Hair", "Eyebrows"]): c.set_visibility(False, False)
        for k, n in GR.items():
            if "Built" + k in ac: ac["Built" + k].destroy_actor()
            g = ess.spawn_actor_from_object(unreal.load_asset(f"/Game/Twin6Groom/{n}"), unreal.Vector(0, 0, 0)); g.set_actor_label("Built" + k); c = g.get_component_by_class(unreal.GroomComponent)
            g.root_component.attach_to_component(f, "", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
            c.set_editor_property("binding_asset", unreal.load_asset(f"/Game/TwinPreset/Bind/{n}{SUF}")); o = ac["Groom" + k].get_component_by_class(unreal.GroomComponent) if "Groom" + k in ac else None; fm = unreal.load_asset({"Hair": "/Game/Twin6Groom/M_DavidHair", "Brows": "/Game/Twin6Groom/M_DavidBrow", "Lashes": "/Game/Twin6Groom/M_DavidLash"}[k])      # twin groom actor absent (fresh level): the saved groom materials
            for i in range(c.get_num_materials()): c.set_material(i, o.get_material(i) if o else fm)
            out["Built" + k] = [c.get_editor_property("binding_asset").get_name(), str(g.get_actor_location())]
        if A.get("skin", True):
            t = unreal.load_asset("/Game/Twin6Groom/T_DavidSkin"); n = 0
            for i, s in enumerate(f.get_material_slot_names()):
                if str(s).startswith("head"):
                    m = f.get_material(i)
                    if not isinstance(m, unreal.MaterialInstanceDynamic): m = f.create_dynamic_material_instance(i, m)
                    m.set_texture_parameter_value("Basecolor Baked", t); n += 1
            out["skin_slots"] = n
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_bm_dress.json", "w"), indent=1)
