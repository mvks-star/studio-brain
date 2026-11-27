import bpy
bpy.ops.wm.open_mainfile(filepath=r'C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3\models\toboggan.blend')
col=bpy.data.collections['Sled_TobogganGameReady']
vs=[o.matrix_world @ v.co for o in col.all_objects if o.type=='MESH' for v in o.data.vertices]
print('bbox',[(min(v[i] for v in vs),max(v[i] for v in vs)) for i in range(3)])
