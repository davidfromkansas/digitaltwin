import unreal
c = unreal.load_asset("/Game/Twin/David")
s = c.skin_settings
for k in ("skin", "desired_texture_sources_resolutions", "texture_material_overrides"):
    unreal.log(f"[TWIN] {k}: {s.get_editor_property(k)}")
for p in ("has_high_resolution_textures", "has_synthesized_textures"):
    try: unreal.log(f"[TWIN] {p}: {getattr(c, p)()}")
    except Exception as e: unreal.log(f"[TWIN] {p}: n/a {e}")
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([c])
