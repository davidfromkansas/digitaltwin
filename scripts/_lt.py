import unreal, json
A=json.load(open(r'C:/Users/Administrator/repos/metahuman-twin/scripts/_lt.json'))
ac={x.get_actor_label(): x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; a=ac["BuiltMH"]
for q in a.get_components_by_class(unreal.GroomComponent):
    if q.get_name() in A.get('groom',{}): q.set_visibility(A['groom'][q.get_name()], False)
f=next(q for q in a.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name()=="Face"); sm=f.get_skeletal_mesh_asset()
for i,m in enumerate(sm.materials):
    s=str(m.material_slot_name)
    if s in A.get('slot',{}): f.set_material(i, unreal.load_asset("/MetaHumanCharacter/Materials/M_Hide") if A['slot'][s] else m.material_interface)
