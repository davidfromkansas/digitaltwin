import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    eal = unreal.EditorAssetLibrary; S = "/Game/Twin6L2/Export_fit54u/David6_fit54u_Head"; D = "/Game/Twin6L2/Export_fit54u/David6_fit54u_Head_L0"
    if eal.does_asset_exist(D): eal.delete_asset(D)
    m = eal.duplicate_asset(S, D)
    sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    out["lods_before"] = sub.get_lod_count(m)
    out["apis"] = [x for x in dir(sub) if "lod" in x.lower()] + [x for x in dir(unreal.EditorSkeletalMeshLibrary) if "lod" in x.lower()]
    try: out["removed"] = unreal.EditorSkeletalMeshLibrary.remove_lo_ds(m, list(range(1, out["lods_before"])))
    except Exception as e: out["rm_err"] = repr(e)
    out["lods_after"] = sub.get_lod_count(m)
    out["userdata"] = [type(x).__name__ for x in (m.get_editor_property("asset_user_data") or [])]
    out["ppanim"] = str(m.get_editor_property("post_process_anim_blueprint"))
    eal.save_asset(D)
except Exception as e:
    out["error"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/ue_l0.json", "w"), indent=1)
