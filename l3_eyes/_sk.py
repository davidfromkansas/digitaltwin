import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='C:/Users/Administrator/repos/metahuman-twin/export/take6_l2/David6_fit54t_Rig_UE.fbx')
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        k=[b.name for b in o.data.shape_keys.key_blocks]
        print('SK',o.name,len(o.data.vertices),len(k),[n for n in k if 'link' in n.lower() or 'lid' in n.lower()][:60])
import numpy as np
o=[o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys and len(o.data.vertices)>30000][0]
kb=o.data.shape_keys.key_blocks
def co(k):
    a=np.zeros(len(o.data.vertices)*3); k.data.foreach_get('co',a); return a.reshape(-1,3)
B=co(kb[0]); out={'basis':B,'scale':np.array(o.matrix_world.to_scale())}
for n in ['eye_blink_L','eye_blink_R','eye_lowerLidUp_L','eye_lowerLidUp_R','eye_upperLidUp_L','eye_upperLidUp_R']:
    d=co(kb['head_lod0_mesh__'+n])-B; out[n]=d
    print('SK',n,'max',np.abs(d).max(),'n>1e-4',(np.linalg.norm(d,axis=1)>1e-4).sum())
print('SK bbox',B.min(0),B.max(0),out['scale'], [ (m.type) for m in o.modifiers], len(o.vertex_groups))
np.savez('C:/Users/Administrator/repos/metahuman-twin/l3_eyes/_blink_sk.npz',**out)
