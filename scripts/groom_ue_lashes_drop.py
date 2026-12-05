"""Remove the lash groom actor from the level before its groom asset or binding is re-imported (re-importing under a live bound groom crashed the editor)."""
import unreal
for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if x.get_actor_label() == "GroomLashes": x.destroy_actor()
