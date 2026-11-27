import sys, os, bpy
S = r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"
W = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"
d={}; exec(open(os.path.join(S,'bl_compare.py'),encoding='utf-8').read(),d)
rgb,a=d['_load'](os.path.join(W,'refs','crops','toboggan_side.png'))
for t in (40,60,80,100,120,140,160,180,200):
    m=d['_mask'](rgb,a,t); print(t,d['_bbox'](m),int(m.sum()))
