import unreal, json
o={}
try:
    d="/Game/TwinPreset/Built/KelvinLidZc/Grooms/"
    pk=[unreal.load_package(d+n) for n in ("Eyelashes_S_Sparse","Eyelashes_S_Sparse_Binding","Peachfuzz_M_Thin","Peachfuzz_M_Thin_Binding")]
    o['pk']=[str(p) for p in pk]
    o['r']=str(unreal.EditorLoadingAndSavingUtils.reload_packages(pk, unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE))
except Exception as e: o['err']=repr(e)
f=open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_rl.json","w"); json.dump(o,f); f.close()
