"""Import export/take6_groom/David_LashesMH.abc (our lash strands carried onto MetaHuman's groom source head, l5_groom/lash_to_groomhead.py) as /Game/Twin6Groom/David_LashesMH. A separate asset: David_Lashes is not touched."""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    t = unreal.AssetImportTask(); t.filename = f"{R}/export/take6_groom/David_LashesMH.abc"; t.destination_path = "/Game/Twin6Groom"; t.destination_name = "David_LashesMH"; t.automated = True; t.replace_existing = True; t.save = True
    o = unreal.GroomImportOptions(); cs = unreal.GroomConversionSettings(); cs.rotation = unreal.Vector(0, 0, 0); cs.scale = unreal.Vector(1, 1, 1); o.conversion_settings = cs; t.options = o; t.factory = unreal.HairStrandsFactory()
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); out["imported"] = [str(p) for p in t.imported_object_paths]
except Exception as e: out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/import_lashes_mh.json", "w"))
