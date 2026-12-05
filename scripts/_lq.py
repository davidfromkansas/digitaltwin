import unreal, json
out={}
try:
    for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        l=x.get_actor_label()
        if 'Built' in l or 'MH' in l or 'Kelvin' in l:
            o=out.setdefault(l+'|'+x.get_name(),{'hidden':x.is_hidden_ed(),'loc':str(x.get_actor_location()),'cls':x.get_class().get_name()})
            for q in x.get_components_by_class(unreal.GroomComponent):
                o[q.get_name()]={'vis':q.is_visible(),'asset':str(q.groom_asset.get_path_name()) if q.groom_asset else None,'bind':str(q.binding_asset.get_path_name()) if q.binding_asset else None}
            for f in x.get_components_by_class(unreal.SkeletalMeshComponent):
                sm=f.get_skeletal_mesh_asset()
                if sm and f.get_name()=='Face':
                    o['face']=sm.get_path_name(); o['mats']={str(m.material_slot_name):f.get_material(i).get_name() for i,m in enumerate(sm.materials)}
except Exception as e: out['err']=repr(e)
f=open(r'C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_lq.json','w');json.dump(out,f);f.close()
