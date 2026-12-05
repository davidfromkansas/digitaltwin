import unreal
c = unreal.load_asset("/Game/Twin/David")
unreal.log(f"[TWIN] hires={c.get_editor_property('has_high_resolution_textures')}")
s = c.skin_settings
unreal.log(f"[TWIN] enable_tex_overrides={s.enable_texture_overrides} overrides={s.texture_overrides}")
for p in sorted(dir(c)):
    if not p.startswith('_') and any(k in p for k in ('texture','synth','rig','dna')):
        unreal.log(f"[TWIN] attr {p}")
