"""Neutral review light for the head in the open level (not saved): sun from front-above-left of the face, white, stronger sky fill."""
import unreal, json
CATCH = 0.08
CONTACT = 0.02
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        n = a.get_actor_label()
        if n == "DirectionalLight":
            a.set_actor_rotation(unreal.Rotator(roll=0, pitch=-32, yaw=-80), False); c = a.get_component_by_class(unreal.DirectionalLightComponent); c.set_intensity(2.0); c.set_light_color(unreal.LinearColor(1, 1, 1, 1)); c.set_editor_property("use_temperature", False); c.set_editor_property("contact_shadow_length", CONTACT); c.set_editor_property("contact_shadow_length_in_ws", False); out["sun"] = True; out["contact"] = CONTACT      # screen-space contact shadows: lids and lashes shade the eyeball where they meet it
        if n == "SkyLight":
            c = a.get_component_by_class(unreal.SkyLightComponent); c.set_intensity(3.0); c.recapture_sky(); out["sky"] = True
    ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); have = {a.get_actor_label(): a for a in ess.get_all_level_actors()}
    for n, yaw, inten in (("Fill_L", 0, 0.9), ("Fill_R", 180, 0.9), ("Fill_B", 90, 1.1)):      # shadowless fill from both sides and behind, so the fade and nape are readable in the side and back shots
        a = have.get(n) or ess.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 300)); a.set_actor_label(n); a.set_actor_rotation(unreal.Rotator(roll=0, pitch=-15, yaw=yaw), False)
        c = a.get_component_by_class(unreal.DirectionalLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(inten); c.set_light_color(unreal.LinearColor(1, 1, 1, 1)); c.set_cast_shadows(False); c.set_editor_property("atmosphere_sun_light", False); c.set_editor_property("lighting_channels", unreal.LightingChannels(channel0=False, channel1=True, channel2=False)); out.setdefault("fill", []).append(n)
    try:      # eye catchlight, as games add for close-ups: a small weak lamp in front of and above the face. Its diffuse share is under a tenth of the sun's; on the glossy cornea it leaves one small highlight
        a = have.get("EyeCatch") or ess.spawn_actor_from_class(unreal.PointLight, unreal.Vector(6, 60, 158)); a.set_actor_label("EyeCatch"); a.set_actor_location(unreal.Vector(6, 60, 158), False, False)
        c = a.get_component_by_class(unreal.PointLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS); c.set_intensity(CATCH); c.set_cast_shadows(False); c.set_editor_property("source_radius", 2.0); c.set_editor_property("attenuation_radius", 200.0); out["catch"] = CATCH
    except Exception as e: out["catch_err"] = repr(e)
    for a in ess.get_all_level_actors():      # fills light the skin only (channel 1): unshadowed light on strand hair turns it grey
        for c in a.get_components_by_class(unreal.SkeletalMeshComponent): c.set_editor_property("lighting_channels", unreal.LightingChannels(channel0=True, channel1=True, channel2=False)); out["skin_ch1"] = out.get("skin_ch1", 0) + 1
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_light.json", "w"))
