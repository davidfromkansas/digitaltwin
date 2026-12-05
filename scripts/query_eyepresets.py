import unreal
a = unreal.load_asset("/MetaHumanCharacter/Tools/EyePresets/EyePresets")
unreal.log(f"[TWIN] type {type(a).__name__}")
for n in dir(a):
    if not n.startswith('_'):
        try:
            v = a.get_editor_property(n)
            unreal.log(f"[TWIN] prop {n}: {str(v)[:3000]}")
        except Exception:
            pass
