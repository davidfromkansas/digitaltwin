
import unreal, json
ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actor = next(a for a in ess.get_all_level_actors() if a.get_actor_label() == "M3PoseActor")
c = actor.skeletal_mesh_component
pp = c.get_post_process_instance()
print("jawcurve", pp.get_curve_value("head_lod0_mesh__jaw_open"), "forcedlod", c.get_editor_property("forced_lod_model"))
for lod in (0, 1):
    dm = unreal.DynamicMesh()
    o = unreal.GeometryScriptCopyMeshFromComponentOptions()
    o.requested_lod = unreal.GeometryScriptMeshReadLOD(lod_type=unreal.GeometryScriptLODType.SOURCE_MODEL, lod_index=lod)
    r = unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c, dm, o, False)
    print("lod", lod, "outcome", r[-1])
    vl = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
    print("ret", type(vl), [type(x) for x in vl] if isinstance(vl, tuple) else "")
    lst = next((x for x in (vl if isinstance(vl, tuple) else (vl,)) if isinstance(x, unreal.GeometryScriptVectorList)), None)
    P = unreal.GeometryScript_List.convert_vector_list_to_array(lst)
    print("nv", len(P))
    json.dump([[p.x, p.y, p.z] for p in P], open("C:/Users/Administrator/repos/metahuman-twin/gates/out_take6/m3_fit54t_ue/ue/_skin_jaw_open_lod%d.json" % lod, "w"))
