import sys, os, json, bpy, numpy as np
S = r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"
W = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"
OUT = os.path.join(W, "toboggan_gate")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "models", "toboggan.blend"))
qa, cmp = {}, {}
exec(open(os.path.join(S, "bl_qa.py"), encoding="utf-8").read(), qa)
exec(open(os.path.join(S, "bl_compare.py"), encoding="utf-8").read(), cmp)

def make_color_matte(src, dst):
    rgb, _ = cmp["_load"](src)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    wood = (r > 105) & (g > 50) & (r > g * 1.05) & (g > b * 1.10)
    red = (r > 110) & (r > g * 1.55) & (r > b * 1.35)
    gold = (r > 120) & (g > 75) & (b < 135) & (r > g * 0.95)
    m = wood | red | gold
    # Include a one-pixel outline fringe, but never the neutral grey ground shadow.
    m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    rgba = np.concatenate([rgb / 255.0, m[..., None].astype(np.float32)], axis=2)
    img = bpy.data.images.new(os.path.basename(dst), rgb.shape[1], rgb.shape[0], alpha=True)
    img.pixels = rgba[::-1].ravel().tolist()
    img.filepath_raw = dst; img.file_format = "PNG"; img.save(); bpy.data.images.remove(img)

refs = {}
for v in ("side", "top"):
    p = os.path.join(OUT, f"toboggan_{v}_matte.png")
    make_color_matte(os.path.join(W, "refs", "crops", f"toboggan_{v}.png"), p)
    refs[v] = p
refs["top"] = os.path.join(W, "refs", "crops", "toboggan_top.png")
views = qa["ortho_views"]("Sled_TobogganGameReady", OUT, "toboggan", views=("side", "top"), size=1024, side_from="+X")
res = {}
for v, p in views.items():
    r = cmp["compare"](refs[v], p, OUT, v, fit="height", ref_tol=40)
    res[v] = {k: r[k] for k in ("iou", "aspect_ref", "aspect_render", "aspect_diff", "band_max_err", "centroid_offset")}
res["gates"] = {k: v for k, v in qa["gates"]("Sled_TobogganGameReady", budget=1200).items() if k in ("pass", "tris", "hard_fail", "warn")}
with open(os.path.join(OUT, "toboggan_qa.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2)
print("##TOBOGGAN_GATE##" + json.dumps(res))
