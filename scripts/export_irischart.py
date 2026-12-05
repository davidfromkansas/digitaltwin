import unreal
for p, f in (("/MetaHumanCharacter/Lookdev_UHM/Eye/Textures/T_iris_color_picker", "iris_color_picker.tga"),):
    t = unreal.AssetExportTask(); t.object = unreal.load_asset(p); t.filename = "C:/Users/Administrator/repos/metahuman-twin/export/grooms/" + f
    t.automated = True; t.prompt = False; t.replace_identical = True
    unreal.log(f"[TWIN] {f}: {unreal.Exporter.run_asset_export_task(t)}")
