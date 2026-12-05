import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    m = unreal.load_asset("/Game/TwinPreset/Built/KelvinLidZ/Face/SKM_Kelvin_LidZ_FaceMesh"); t = unreal.AssetExportTask(); t.object = m; t.filename = f"{R}/export/mh_presets/KelvinLidZBuilt_face.fbx"; t.automated = True; t.replace_identical = True; t.prompt = False; o = unreal.FbxExportOption(); o.level_of_detail = False; t.options = o; out["export"] = unreal.Exporter.run_asset_export_task(t)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_built_export.json", "w"))
