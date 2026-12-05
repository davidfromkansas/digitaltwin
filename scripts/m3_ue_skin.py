"""Dump the posed (skinned + morphed) LOD0 skin vertex positions of M3PoseActor, as Unreal computes them. Args: scripts/_ue_pose_args.json {skin: out.json}"""
import unreal, json
A = json.load(open("C:/Users/Administrator/repos/metahuman-twin/scripts/_ue_pose_args.json"))
ess = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c = next(a for a in ess.get_all_level_actors() if a.get_actor_label() == "M3PoseActor").skeletal_mesh_component
o = unreal.GeometryScriptCopyMeshFromComponentOptions()
o.requested_lod = unreal.GeometryScriptMeshReadLOD(lod_type=unreal.GeometryScriptLODType.SOURCE_MODEL, lod_index=0)
dm = unreal.DynamicMesh(); unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c, dm, o, False)
P = unreal.GeometryScript_List.convert_vector_list_to_array(unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)[1])
with open(A["skin"], "w") as f: json.dump([[p.x, p.y, p.z] for p in P], f)
