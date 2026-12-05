"""Export a texture asset to a file (read-only). args scripts/_texexp.json {"asset":, "out":}"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_texexp.json")); a = unreal.load_asset(A["asset"]); out["size"] = [a.blueprint_get_size_x(), a.blueprint_get_size_y()]; out["comp"] = str(a.get_editor_property("compression_settings")); out["srgb"] = a.get_editor_property("srgb")
    t = unreal.AssetExportTask(); t.object = a; t.filename = A["out"]; t.automated = True; t.replace_identical = True; t.prompt = False; out["export"] = unreal.Exporter.run_asset_export_task(t)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_texexp.json", "w"))
