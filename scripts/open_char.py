import unreal
c = unreal.load_asset("/Game/Twin/David")
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([c])
unreal.log("[TWIN] opened")
