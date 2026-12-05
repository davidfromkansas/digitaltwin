import bpy
for o in bpy.data.objects:
    if o.type!='MESH': continue
    cnt={}
    for p in o.data.polygons: cnt[p.material_index]=cnt.get(p.material_index,0)+1
    for i,m in enumerate(o.data.materials):
        imgs=[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m and m.use_nodes else []
        print("MATL",o.name,i,m.name if m else None,cnt.get(i,0),imgs)
