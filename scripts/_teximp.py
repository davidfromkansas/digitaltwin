"""Import a png as a new texture under /Game/Twin6Groom (never replaces T_DavidSkin). args scripts/_teximp.json {"src":, "name":, "normal": bool}"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_teximp.json")); assert A["name"] != "T_DavidSkin"; t = unreal.AssetImportTask(); t.filename = A["src"]; t.destination_path = "/Game/Twin6Groom"; t.destination_name = A["name"]; t.replace_existing = True; t.automated = True; t.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); a = unreal.load_asset("/Game/Twin6Groom/" + A["name"]); out["tex"] = a.get_path_name(); out["size"] = [a.blueprint_get_size_x(), a.blueprint_get_size_y()]
    if A.get("linear"): a.set_editor_property("srgb", False); unreal.EditorAssetLibrary.save_loaded_asset(a)
    if A.get("normal"): a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("srgb", False); unreal.EditorAssetLibrary.save_loaded_asset(a)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_teximp.json", "w"))
