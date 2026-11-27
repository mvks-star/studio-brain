import sys, os, bpy
S=r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"; W=r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"; d={}; exec(open(os.path.join(S,'bl_compare.py'),encoding='utf-8').read(),d)
for v in ('side','top'):
 ref=os.path.join(W,'toboggan_gate',f'toboggan_{v}_matte.png'); ren=os.path.join(W,'toboggan_gate',f'toboggan_{v}.png')
 for fit in ('height','both'):
  r=d['compare'](ref,ren,os.path.join(W,'codex_work','fit_diffs'),f'{v}_{fit}',fit=fit)
  print(v,fit,{k:r[k] for k in ('iou','aspect_diff','band_max_err')})
