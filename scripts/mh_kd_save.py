import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    eal = unreal.EditorAssetLibrary; L = [str(a) for a in eal.list_assets("/Game/TwinPreset/Built", True, False)]; out["n"] = len(L); out["assets"] = L[:400]
    out["saved"] = eal.save_directory("/Game/TwinPreset/Built", True, True)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_kd_save.json", "w"), indent=1)
