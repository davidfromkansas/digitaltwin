import bpy
for o in bpy.data.objects:
    sk = len(o.data.shape_keys.key_blocks) if o.type == 'MESH' and o.data.shape_keys else 0
    print("VAL", o.type, o.name, len(o.data.bones) if o.type == 'ARMATURE' else (len(o.data.vertices) if o.type == 'MESH' else ''), "sk", sk)
print("VAL images", len(bpy.data.images), "packed", sum(1 for i in bpy.data.images if i.packed_file))
