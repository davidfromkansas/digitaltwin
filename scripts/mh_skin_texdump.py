"""Write the preset preview head material's generated (transient, source-less) Normal and Cavity textures to export/mh_presets/tex/<name>.hdr, by drawing each through an unlit material into a float render target.
Normal is written as n*0.5+0.5 (linear). -> export/take6_groom/mh_skin_texdump.json"""
import unreal, json, os
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; at = unreal.AssetToolsHelpers.get_asset_tools(); D = "/Game/TwinPreset"
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); p = next(x for x in acts if x.get_actor_label() == "PresetMH"); f = next(c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Face")
    m = f.get_material([str(s) for s in f.get_material_slot_names()].index("head_shader_shader")); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); d = f"{R}/export/mh_presets/tex"; os.makedirs(d, exist_ok=True)
    for n, st, nrm in (("Normal", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, True), ("Cavity", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, False), ("Basecolor", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, False)):
        t = m.get_texture_parameter_value(n); P = f"{D}/M_Dump_{n}"; dm = unreal.load_asset(P) if eal.does_asset_exist(P) else at.create_asset(f"M_Dump_{n}", D, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(dm)
        dm.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT); s = mel.create_material_expression(dm, unreal.MaterialExpressionTextureSampleParameter2D, -600, 0); s.set_editor_property("parameter_name", "T"); s.set_editor_property("texture", t); s.set_editor_property("sampler_type", st)
        if nrm:
            a = mel.create_material_expression(dm, unreal.MaterialExpressionConstantBiasScale, -300, 0); a.set_editor_property("bias", 1.0); a.set_editor_property("scale", 0.5); mel.connect_material_expressions(s, "RGB", a, ""); mel.connect_material_property(a, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        else: mel.connect_material_property(s, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.recompile_material(dm); rt = unreal.RenderingLibrary.create_render_target2d(w, 1024, 1024, unreal.TextureRenderTargetFormat.RTF_RGBA16F); unreal.RenderingLibrary.draw_material_to_render_target(w, rt, dm)
        unreal.RenderingLibrary.export_render_target(w, rt, d, n + ".hdr"); out[n] = True
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_skin_texdump.json", "w"), indent=1)
