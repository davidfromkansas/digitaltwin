"""Show or hide whole material sections of BuiltMH's face at every LOD (level only). args scripts/_sec.json {"slots": [slot name prefixes], "show": bool} -> export/take6_groom/_sec.json"""
import unreal, json
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_sec.json")); ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    a = next(x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == "BuiltMH"); f = next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == "Face"); sm = f.get_skeletal_mesh_asset()
    names = [str(s) for s in f.get_material_slot_names()]; out["lods"] = ss.get_lod_count(sm); out["pred"] = f.get_predicted_lod_level() if hasattr(f, "get_predicted_lod_level") else None
    for lod in range(ss.get_lod_count(sm)):
        for sec in range(ss.get_num_sections(sm, lod)):
            i = ss.get_lod_material_slot(sm, lod, sec)
            if 0 <= i < len(names) and names[i].startswith(tuple(A["slots"])): f.show_material_section(i, sec, A["show"], lod); out.setdefault(names[i], []).append([lod, sec])
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/_sec.json", "w"))
