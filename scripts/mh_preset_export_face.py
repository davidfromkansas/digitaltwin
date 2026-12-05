"""Export the face mesh of the preset preview actor "PresetMH" to FBX (read-only) -> export/mh_presets/<args name>_face.fbx; args scripts/_pef.json {"name": "KelvinDavid"} -> export/take6_groom/mh_preset_export_face.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    n = json.load(open(f"{R}/scripts/_pef.json"))["name"]; a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "PresetMH")
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        m = c.get_skeletal_mesh_asset(); out[c.get_name()] = m.get_path_name() if m else None
        if m and "face" in c.get_name().lower():
            t = unreal.AssetExportTask(); t.object = m; t.filename = f"{R}/export/mh_presets/{n}_face.fbx"; t.automated = True; t.replace_identical = True; t.prompt = False; o = unreal.FbxExportOption(); o.level_of_detail = False; t.options = o; out["export"] = unreal.Exporter.run_asset_export_task(t)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_preset_export_face.json", "w"), indent=1)
