import sys, os, bpy, numpy as np
S=r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"; W=r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"; sys.path.insert(0,S); import lpm_trace as tr
for n in ('side','top'):
 rgb,_=tr.load(os.path.join(W,'refs','crops',f'toboggan_{n}.png')); r,g,b=[rgb[...,i] for i in range(3)]; m=tr.mask(rgb); wood=(r>105)&(g>50)&(r>g*1.05)&(g>b*1.10); red=(r>110)&(r>g*1.55)&(r>b*1.35); gold=(r>120)&(g>75)&(b<135)&(r>g*.95); mm=m&(wood|red|gold); lab,sizes=tr._components(mm); print(n,'components',len(sizes),sorted(sizes.values(),reverse=True)[:20])
