import unreal, os
OUT = "C:/Users/Administrator/repos/metahuman-twin/export/diag"; os.makedirs(OUT, exist_ok=True)
paths = [p.split(".")[0] for p in unreal.EditorAssetLibrary.list_assets("/Game/Twin", recursive=True) if "/SK_DavidIdentity" in p and not p.endswith("_DNA") and "_DNA." not in p]
for ap in paths:
    a = unreal.load_asset(ap)
    if not isinstance(a, unreal.SkeletalMesh): continue
    t = unreal.AssetExportTask(); t.object = a; t.filename = f"{OUT}/{ap.split('/')[-1]}.fbx"
    t.automated = True; t.prompt = False; t.replace_identical = True
    o = unreal.FbxExportOption(); o.level_of_detail = False; o.collision = False; t.options = o
    unreal.log(f"[TWIN] {ap} -> {unreal.Exporter.run_asset_export_task(t)}")
