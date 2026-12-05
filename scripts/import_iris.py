"""Import David's authored iris (l3_eyes/david_iris.png + normal) into /Game/Twin6Groom."""
import unreal
R = "C:/Users/Administrator/repos/metahuman-twin/l3_eyes/"; D = "/Game/Twin6Groom"; at = unreal.AssetToolsHelpers.get_asset_tools()
for src, name, nrm in [("david_iris.png", "T_David_Iris", False), ("david_iris_n.png", "T_David_Iris_N", True), ("david_sclera.png", "T_David_Sclera", False)]:
    t = unreal.AssetImportTask(); t.filename = R + src; t.destination_path = D; t.destination_name = name; t.replace_existing = True; t.automated = True; t.save = True; at.import_asset_tasks([t])
    x = unreal.load_asset(f"{D}/{name}")
    if nrm: x.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); x.set_editor_property("srgb", False)
    unreal.EditorAssetLibrary.save_loaded_asset(x)
