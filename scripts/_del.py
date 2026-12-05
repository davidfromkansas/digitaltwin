import unreal, json
o = {}; e = unreal.EditorAssetLibrary; ar = unreal.AssetRegistryHelpers.get_asset_registry()
o["bind"] = [str(x) for x in e.list_assets("/Game/TwinPreset/Bind", recursive=False)]; o["built"] = [str(x) for x in e.list_assets("/Game/TwinPreset/Built", recursive=False, include_folder=True)]
T = ["/Game/TwinPreset/Built/KelvinLid", "/Game/TwinPreset/Built/KelvinLidW", "/Game/TwinPreset/Kelvin_Lid", "/Game/TwinPreset/Kelvin_LidW"] + [x.split(".")[0] for x in o["bind"] if x.split(".")[0].endswith(("BuiltLid", "BuiltLidW"))]
ext = set()
for d in T[:2]:
    for a in e.list_assets(d, recursive=True):
        for r in ar.get_referencers(a.split(".")[0], unreal.AssetRegistryDependencyOptions()) or []:
            r = str(r)
            if not r.startswith(tuple(T)): ext.add(r)
o["external_refs"] = sorted(ext)
world = [x.get_actor_label() + ":" + str([c.get_skeletal_mesh_asset().get_path_name() for c in x.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset()]) for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_components_by_class(unreal.SkeletalMeshComponent)]
o["world"] = [w for w in world if "KelvinLid/" in w or "KelvinLidW/" in w]
import os
if os.environ.get("X") or json.load(open("C:/Users/Administrator/repos/metahuman-twin/scripts/_del.json")).get("go"):
    for p in T:
        try: o[p] = e.delete_directory(p) if e.does_directory_exist(p) else e.delete_asset(p)
        except Exception as x: o[p] = repr(x)
json.dump(o, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_del.json", "w"), indent=0)
