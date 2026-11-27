import sys, os, json
S = r"C:\Users\MaxSp\.claude\skills\blender-image-to-3d\scripts"
W = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\ragdoll-sledding\sleds_r3"
OUT = W + r"\claude_gate"
qa, cmp = {}, {}
exec(open(S + r"\bl_qa.py", encoding="utf-8").read(), qa)
exec(open(S + r"\bl_compare.py", encoding="utf-8").read(), cmp)
views = qa["ortho_views"]("Sled_SleighGameReady", OUT, "sleigh", views=("side", "top", "front", "back"), size=1024, side_from="-X")
res = {}
for v, p in views.items():
    r = cmp["compare"](W + rf"\refs\views\Sleigh_{v}.png", p, OUT, v)
    res[v] = {k: r[k] for k in ("iou", "aspect_ref", "aspect_render", "aspect_diff", "band_max_err", "centroid_offset")}
res["gates"] = {k: v for k, v in qa["gates"]("Sled_SleighGameReady", budget=2000).items() if k in ("pass", "tris", "hard_fail", "warn")}
result = res
