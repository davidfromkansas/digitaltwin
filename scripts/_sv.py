import unreal, json
out={}
el=unreal.EditorAssetLibrary
for d in ["/Game/TwinPreset/Built/KelvinLidZc","/Game/TwinPreset"]:
    try: out[d]=el.save_directory(d, only_if_is_dirty=True, recursive=True)
    except Exception as e: out[d]=repr(e)
json.dump(out,open(r'C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_sv.json','w'))
