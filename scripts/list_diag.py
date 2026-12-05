import unreal
for p in unreal.EditorAssetLibrary.list_assets("/Game", recursive=True):
    if "Tmpl" in p or "/Diag" in p:
        a = unreal.load_asset(p.split(".")[0]); unreal.log(f"[TWIN] {p} {type(a).__name__}")
