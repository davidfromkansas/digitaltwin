import unreal, os
OUT = "C:/Users/Administrator/repos/metahuman-twin/export/grooms"
os.makedirs(OUT, exist_ok=True)
G = "/MetaHumanCharacter/Optional/Grooms"
def log(m): unreal.log(f"[TWIN] {m}")
def exp(path, fname):
    a = unreal.load_asset(path)
    if a is None:
        log(f"missing {path}"); return
    t = unreal.AssetExportTask()
    t.object = a; t.filename = f"{OUT}/{fname}"; t.automated = True; t.prompt = False; t.replace_identical = True
    if fname.endswith(".fbx"):
        o = unreal.FbxExportOption(); o.level_of_detail = False; o.collision = False; t.options = o
    log(f"{type(a).__name__} {path} -> {fname}: {unreal.Exporter.run_asset_export_task(t)}")
exp(f"{G}/GroomMesh/MH_Groom_Head", "MH_Groom_Head.fbx")
for kind, name in (("Hair", "Hair_S_Messy"), ("Hair", "Hair_S_BrushCut"), ("Hair", "Hair_S_Casual"), ("Eyebrows", "Eyebrows_M_Natural"), ("Eyebrows", "Eyebrows_M_Dense")):
    base = f"{G}/GroomAssets/{kind}/{name}/{name}"
    exp(f"{base}_CardsMesh_Group0_LOD0", f"{name}_cards.fbx")
    for suf in ("CardsAtlas_Attribute", "CardsAtlas_Tangent"):
        exp(f"{base}_{suf}", f"{name}_{suf}.tga")
    g = unreal.load_asset(base)
    if g: log(f"groom {name} groups={len(g.get_editor_property('hair_groups_cards'))}")
log("GROOMS DONE")
