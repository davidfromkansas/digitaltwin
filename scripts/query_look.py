import unreal
c = unreal.load_asset("/Game/Twin/David")
s = c.skin_settings.skin
unreal.log(f"[TWIN] skin u={s.u} v={s.v} face_idx={s.face_texture_index} body_idx={s.body_texture_index} rough={s.roughness}")
f = c.skin_settings.freckles
unreal.log(f"[TWIN] freckles {f}")
i = c.eyes_settings.eye_left.iris
unreal.log(f"[TWIN] iris pattern={i.pattern} pu={i.primary_color_u} pv={i.primary_color_v} su={i.secondary_color_u} sv={i.secondary_color_v} sat={i.global_saturation}")
col = c.internal_collection
unreal.log(f"[TWIN] slots {[str(n) for n in col.get_slot_names()]}")
unreal.log(f"[TWIN] items {[str(col.get_item_display_name(k)) for k in col.get_all_item_keys()]}")
unreal.log(f"[TWIN] sel {[(str(d.selection.slot_name)) for d in col.default_instance.get_slot_selection_data()]}")
unreal.log(f"[TWIN] head_model {c.get_editor_property('head_model_settings') if hasattr(c,'head_model_settings') else 'n/a'}")
