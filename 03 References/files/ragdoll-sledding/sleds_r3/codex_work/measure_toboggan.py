import sys, os, json
S = r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"
sys.path.insert(0, S)
import lpm_trace as tr
import numpy as np
ROOT = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"
for name in ("toboggan_side", "toboggan_top", "toboggan_hero"):
    rgb, _ = tr.load(os.path.join(ROOT, "refs", "crops", name + ".png"))
    bg = tr.background(rgb)
    m = tr.mask(rgb)
    ys, xs = np.nonzero(m)
    print(name, "shape", rgb.shape[:2], "bg", bg.tolist(), "bbox", (int(xs.min()), int(ys.min()), int(xs.max()+1), int(ys.max()+1)), "fg", int(m.sum()))
    if name == "toboggan_side":
        r,g,b = [rgb[...,i] for i in range(3)]
        wood = m & (r > g*1.12) & (g > b*1.15) & (r > 125) & (g > 75)
        red = m & (r > 120) & (r > g*1.7) & (r > b*1.5)
        gold = m & (r > 120) & (g > 80) & (b < 120) & (r > g*1.0)
        for lab, mm in (("wood",wood),("red",red),("gold",gold)):
            ys2,xs2=np.nonzero(mm)
            print(" ",lab,"bbox",(int(xs2.min()),int(ys2.min()),int(xs2.max()+1),int(ys2.max()+1)),"px",int(mm.sum()))
        rows=np.arange(m.shape[0])[:,None]; cols=np.arange(m.shape[1])[None,:]
        plank=wood & ((rows>=245) | (cols<310))
        deck=wood & (rows>=145) & (rows<245)
        for lab,mm in (("plank",plank),("deck",deck)):
            ys2,xs2=np.nonzero(mm)
            print(" ",lab,"bbox",(int(xs2.min()),int(ys2.min()),int(xs2.max()+1),int(ys2.max()+1)),"px",int(mm.sum()))
