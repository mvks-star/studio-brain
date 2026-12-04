# Measure the turnaround silhouettes (Gingerbread has the plainest silhouette: body, head, ears, nose, arms, tail).
# Prints per-row widths (front) and per-row front/back x (side) in px with the floor row and top row.
import bpy, os, json
import numpy as np
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def mask(name):
    img = bpy.data.images.load(os.path.join(W, "ref", name))
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]   # row 0 = top
    m = (px[..., :3].min(-1) < 0.88)
    return m


res = {}
for skin in ("gingerbread", "santa", "snowman"):
    for view in ("front", "left"):
        m = mask(f"tt_{skin}_{view}.png")
        rows = np.where(m.any(1))[0]; cols = np.where(m.any(0))[0]
        top, bot = int(rows.min()), int(rows.max())
        prof = []
        for r in range(top, bot + 1, 8):
            c = np.where(m[r])[0]
            if len(c) == 0: continue
            # largest run = body (ignores the thin tail / far fragments)
            runs = np.split(c, np.where(np.diff(c) > 2)[0] + 1)
            big = max(runs, key=len)
            prof.append((r - top, int(big.min()), int(big.max()), int(len(big))))
        res[f"{skin}_{view}"] = {"top": top, "bottom": bot, "h": bot - top, "left": int(cols.min()), "right": int(cols.max()), "rows": prof}
for k, v in res.items():
    print("REF", k, "h", v["h"], "x", v["left"], v["right"])
    print("   ", " ".join(f"{r}:{a}-{b}" for r, a, b, n in v["rows"]))
