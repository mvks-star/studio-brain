import sys, os, bpy, json
S = r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"; W=r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"
d={}; exec(open(os.path.join(S,'bl_compare.py'),encoding='utf-8').read(),d)
for v in ('side','top'):
  ref=os.path.join(W,'refs','crops',f'toboggan_{v}.png'); ren=os.path.join(W,'toboggan_gate',f'toboggan_{v}.png')
  print(v)
  for t in (40,80,120,140,160,180,200):
    r=d['compare'](ref,ren,os.path.join(W,'codex_work','variant_diffs'),f'{v}_{t}',ref_tol=t)
    print(t,{k:r[k] for k in ('iou','aspect_diff','band_max_err')})
