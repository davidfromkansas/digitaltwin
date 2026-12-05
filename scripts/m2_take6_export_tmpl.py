import unreal, os
S = "/Game/Twin6c"; OUT = "C:/Users/Administrator/repos/metahuman-twin/export/take6_l1"
NAMES = ["DavidId6_FrontOnly", "DavidId6_FrontEye"]
def log(m): unreal.log(f"[TWIN6T] {m}")
def fbx(ap, fn):
    a = unreal.load_asset(ap); t = unreal.AssetExportTask(); t.object = a; t.filename = f"{OUT}/{fn}"
    t.automated = True; t.prompt = False; t.replace_identical = True
    o = unreal.FbxExportOption(); o.level_of_detail = False; o.collision = False; t.options = o
    log(f"fbx {ap} ({type(a).__name__}) -> {fn}: {unreal.Exporter.run_asset_export_task(t)}")
for n in NAMES:
    try:
        ident = unreal.load_asset(f"{S}/{n}")
        if not ident: log(f"{n}: missing"); continue
        face = ident.get_or_create_part_of_class(unreal.MetaHumanIdentityFace)
        log(f"{n}: is_conformed={face.get_editor_property('is_conformed')} fitted_eyes={face.get_editor_property('has_fitted_eyes')}")
        if not face.get_editor_property('is_conformed'): continue
        face.export_template_mesh(S + f"/L1_{n}", f"Tmpl_{n}")
        fbx(f"{S}/L1_{n}.Tmpl_{n}", f"Tmpl_{n}.fbx")
    except Exception as e:
        unreal.log_error(f"[TWIN6T] {n} failed: {e}")
log("TMPL_DONE")
