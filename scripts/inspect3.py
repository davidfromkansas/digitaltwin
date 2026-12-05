import unreal, os
c = unreal.load_asset("/Game/Twin/David")
unreal.log(f"[TWIN] synth_info={c.get_editor_property('synthesized_face_textures_info')}")
unreal.log(f"[TWIN] hires_body_info={c.get_editor_property('high_res_body_textures_info')}")
st = c.get_editor_property('synthesized_face_textures')
unreal.log(f"[TWIN] synth={st}")
out = "C:/Users/Administrator/repos/metahuman-twin/export/fbx"
os.makedirs(out, exist_ok=True)
for name in ("David_Head", "David_FullBody"):
    a = unreal.load_asset(f"/Game/Twin/Export/{name}")
    t = unreal.AssetExportTask()
    t.object = a
    t.filename = f"{out}/{name}.fbx"
    t.automated = True
    t.prompt = False
    t.replace_identical = True
    o = unreal.FbxExportOption()
    o.export_morph_targets = True
    o.export_preview_mesh = True
    o.level_of_detail = False
    o.ascii = False
    t.options = o
    ok = unreal.Exporter.run_asset_export_task(t)
    unreal.log(f"[TWIN] fbx {name}: {ok} morphs={len(a.get_all_morph_target_names()) if hasattr(a,'get_all_morph_target_names') else '?'}")
