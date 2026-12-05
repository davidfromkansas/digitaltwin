"""Export the plugin's groom source head (the mesh stock grooms are authored on) to FBX, read-only: export/mh_presets/SKM_Groom_Head_Legacy02.fbx"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    for n in ("SKM_Groom_Head_Legacy02",):
        m = unreal.load_asset("/MetaHumanCharacter/Optional/Grooms/GroomMesh/" + n); t = unreal.AssetExportTask(); t.object = m; t.filename = f"{R}/export/mh_presets/{n}.fbx"; t.automated = True; t.replace_identical = True; t.prompt = False
        o = unreal.FbxExportOption(); o.level_of_detail = False; o.vertex_color = False; t.options = o; out[n] = unreal.Exporter.run_asset_export_task(t)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_export_groomhead.json", "w"))
