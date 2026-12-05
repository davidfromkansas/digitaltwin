import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    L = unreal.MetaHumanCharacterExportBlueprintLibrary; out["lib"] = {n: (getattr(L, n).__doc__ or "")[:500] for n in dir(L) if not n.startswith("_") and n not in dir(unreal.Object)}
    for c in ("MetaHumanDNAExportParams", "MetaHumanPosedDNAExportParams"): out[c] = (getattr(unreal, c).__doc__ or "")[:900]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_bm_probe.json", "w"), indent=0)
