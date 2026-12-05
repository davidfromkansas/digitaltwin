import unreal, json
ABC = "C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/David_Hair.abc"; DST = "/Game/Twin6Groom"; out = {}
def log(m): unreal.log(f"[TWIN] {m}")
try:
    t = unreal.AssetImportTask(); t.filename = ABC; t.destination_path = DST; t.destination_name = "David_Hair"; t.automated = True; t.replace_existing = True; t.save = True
    o = unreal.GroomImportOptions(); cs = unreal.GroomConversionSettings(); cs.rotation = unreal.Vector(0, 0, 0); cs.scale = unreal.Vector(1, 1, 1); o.conversion_settings = cs; t.options = o; t.factory = unreal.HairStrandsFactory()
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); out["imported"] = [str(p) for p in t.imported_object_paths]
    g = unreal.load_asset(DST + "/David_Hair"); out["class"] = g.get_class().get_name() if g else None
    if g:
        try: out["groups"] = [dict(curves=i.num_curves, guides=i.num_guides, cvs=i.num_curve_vertices) for i in g.get_editor_property("hair_groups_info")]
        except Exception as e: out["groups_err"] = str(e)
    for p in ("/Game/Twin6L2/David6_fit54t",):
        for d in unreal.EditorAssetLibrary.list_assets(p.rsplit("/", 1)[0], recursive=True)[:400]:
            a = unreal.load_asset(d)
            if isinstance(a, unreal.SkeletalMesh):
                b = a.get_bounds(); out.setdefault("skm", []).append(dict(path=d, origin=[round(v, 1) for v in (b.origin.x, b.origin.y, b.origin.z)], ext=[round(v, 1) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)]))
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/import_groom.json", "w"), indent=1); log(json.dumps(out))
unreal.SystemLibrary.quit_editor()
