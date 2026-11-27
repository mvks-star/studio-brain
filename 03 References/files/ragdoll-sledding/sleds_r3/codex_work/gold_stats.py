import sys,os,bpy,numpy as np
S=r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"; W=r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"; sys.path.insert(0,S); import lpm_trace as tr
rgb,_=tr.load(os.path.join(W,'refs','crops','toboggan_side.png')); r,g,b=[rgb[...,i] for i in range(3)]; m=tr.mask(rgb); gold=m&(r>120)&(g>80)&(b<140)&(r>g*.95); lab,sizes=tr._components(gold); print('gold comps',sorted(sizes.values(),reverse=True)[:10]);
for k,s in sorted(sizes.items(),key=lambda kv:-kv[1])[:6]:
 mm=lab==k; loops=tr.loops(mm,step=2,min_hole=20); print(s,len(tr.simplify(loops[0],3.0)))
