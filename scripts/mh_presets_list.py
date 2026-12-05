"""List the MetaHuman preset characters shipped in the MetaHumanCharacter plugin with whatever properties Python exposes -> export/take6_groom/mh_presets.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_path("/MetaHumanCharacter/Optional/Presets", recursive=True):
        n = str(a.asset_name); o = a.get_asset(); d = {"class": o.get_class().get_name()}
        for p in ("skin_settings", "eyes_settings", "head_model_settings", "makeup_settings", "template_type", "has_high_resolution_textures"):
            try: d[p] = str(o.get_editor_property(p))[:1500]
            except Exception as e: d[p] = "ERR " + repr(e)[:80]
        d["tags"] = {str(k): str(v)[:200] for k, v in (a.get_editor_property("tags_and_values") if hasattr(a, "tags_and_values") else {}).items()} if False else {}
        out[n] = d
    out["_dir"] = [x for x in dir(unreal.MetaHumanCharacter) if not x.startswith("_")][:200]
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_presets.json", "w"), indent=1)
