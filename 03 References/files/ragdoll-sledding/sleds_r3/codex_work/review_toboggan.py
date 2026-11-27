import os, bpy, numpy as np
S = r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"
W = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"
qa = {}
exec(open(os.path.join(S, "bl_qa.py"), encoding="utf-8").read(), qa)
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "models", "toboggan.blend"))
review = os.path.join(W, "review")
os.makedirs(review, exist_ok=True)
qa["review"]("Sled_TobogganGameReady", review, "toboggan", size=900, hero_az=-55, hero_el=22, frames=8)

def load_rgb(path):
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3]
    bpy.data.images.remove(im)
    return a

def fit_cell(a, cw=420, ch=320):
    h, w = a.shape[:2]
    s = min((cw - 12) / w, (ch - 28) / h)
    nw, nh = max(1, int(w*s)), max(1, int(h*s))
    yi = np.clip((np.arange(nh) / s).astype(int), 0, h-1)
    xi = np.clip((np.arange(nw) / s).astype(int), 0, w-1)
    b = a[yi][:, xi]
    out = np.full((ch, cw, 4), 0.82, dtype=np.float32); out[...,3] = 1
    x0, y0 = (cw-nw)//2, 24 + (ch-24-nh)//2
    out[y0:y0+nh, x0:x0+nw, :3] = b
    return out

items = [
    os.path.join(W, "refs", "crops", "toboggan_hero.png"), os.path.join(review, "toboggan_hero.png"),
    os.path.join(W, "refs", "crops", "toboggan_side.png"), os.path.join(W, "toboggan_gate", "toboggan_side.png"),
    os.path.join(W, "refs", "crops", "toboggan_top.png"), os.path.join(W, "toboggan_gate", "toboggan_top.png"),
]
sheet = np.zeros((2*320, 3*420, 4), dtype=np.float32)
for i, p in enumerate(items):
    cell = fit_cell(load_rgb(p))
    sheet[(i//3)*320:(i//3+1)*320, (i%3)*420:(i%3+1)*420] = cell
img = bpy.data.images.new("toboggan_compare", 3*420, 2*320, alpha=True)
img.pixels = sheet[::-1].ravel().tolist()
out = os.path.join(W, "codex_work", "toboggan_compare.png")
img.filepath_raw = out; img.file_format = "PNG"; img.save(); bpy.data.images.remove(img)
print("##REVIEW##", review, out)

