"""Superseded head assets fit48 / fit53 / fit54s in /Game/Twin6L2: list who refers to them; with scripts/_of.json {"delete": true} delete those with no referencers outside their own set. Source FBX/DNA under export/take6_l2 stay. -> export/take6_groom/mh_old_fits.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {"refs": {}, "deleted": [], "kept": []}
try:
    A = json.load(open(f"{R}/scripts/_of.json")); eal = unreal.EditorAssetLibrary; S = []
    for f in ("fit48", "fit53", "fit54s"):
        S += [f"/Game/Twin6L2/David6_{f}"] + [str(a).split(".")[0] for a in eal.list_assets(f"/Game/Twin6L2/Export_{f}", True, False)]
    S = [s for s in S if eal.does_asset_exist(s)]; own = set(S)
    for s in S:
        r = [str(x) for x in eal.find_package_referencers_for_asset(s, False) if str(x) not in own]
        if r: out["refs"][s] = r
    if A.get("delete"):
        for s in S:
            if s in out["refs"]: out["kept"].append(s)
            elif eal.delete_asset(s): out["deleted"].append(s)
            else: out["kept"].append(s)
    out["n"] = len(S)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_old_fits.json", "w"), indent=1)
