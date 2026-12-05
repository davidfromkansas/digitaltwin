"""Remove the preset preview actor(s) "PresetMH" from the review level and close the preset copies' editors (/Game/TwinPreset). Our own actors and assets are not touched."""
import unreal
for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if x.get_actor_label() == "PresetMH": x.destroy_actor()
s = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
for p in unreal.EditorAssetLibrary.list_assets("/Game/TwinPreset", recursive=False):
    a = unreal.load_asset(p)
    if a: s.close_all_editors_for_asset(a)
