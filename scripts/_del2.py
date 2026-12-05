import unreal, json
o={}; e=unreal.EditorAssetLibrary; ar=unreal.AssetRegistryHelpers.get_asset_registry()
T=["/Game/TwinPreset/Built/KelvinLidZc","/Game/TwinPreset/Built/KelvinDavid","/Game/TwinPreset/Bind/David_Brows_BuiltLidZc","/Game/TwinPreset/Bind/David_Hair_BuiltLidZc","/Game/TwinPreset/Bind/David_Brows_Built","/Game/TwinPreset/Bind/David_Hair_Built","/Game/TwinPreset/Bind/David_LashesMH_Built"]
ext=set()
for d in T[:2]:
    for a in e.list_assets(d, recursive=True):
        for r in ar.get_referencers(a.split(".")[0], unreal.AssetRegistryDependencyOptions()) or []:
            r=str(r)
            if not r.startswith(tuple(t+"/" for t in T[:2])) and r not in T: ext.add(r)
o["ext"]=sorted(ext)
o["world"]=[x.get_actor_label()+":"+x.get_class().get_name() for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if "KelvinDavid" in x.get_class().get_name() or "LidZc" in x.get_class().get_name()]
if not ext and not o["world"]:
    for p in T:
        try: o[p]=e.delete_directory(p) if e.does_directory_exist(p) else e.delete_asset(p)
        except Exception as x: o[p]=repr(x)
f=open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_del2.json","w"); json.dump(o,f); f.close()
