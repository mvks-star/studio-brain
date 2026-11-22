import bpy, numpy as np
D = r"C:\Users\MaxSp\OneDrive\Документи\studio-brain\03 References\files\models\plane\ref_views"
COLS = {"red": (215, 30, 25), "white": (232, 232, 232), "glass": (60, 85, 110), "dark": (70, 70, 72), "tire": (25, 25, 28), "grey": (185, 185, 188)}


def load(p):
    img = bpy.data.images.load(p, check_existing=False)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(img)
    return (px[..., :3] * 255).round()


out = {}
for v in ("front", "side", "back", "top", "bottom"):
    rgb = load(D + "\\" + v + ".png")
    rgb = rgb[:925]
    bg = np.median(rgb[:40, :40].reshape(-1, 3), axis=0)
    m = np.abs(rgb - bg).sum(axis=2) > 60
    ys, xs = np.nonzero(m)
    r = {"bg": bg.tolist(), "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}
    cols = np.array(list(COLS.values()), np.float32)
    pix = rgb[m]
    d = np.abs(pix[:, None] - cols[None]).sum(axis=2)
    best = d.argmin(1)
    ok = d.min(1) < 80
    for i, n in enumerate(COLS):
        s = (best == i) & ok
        if s.sum() < 20:
            continue
        r[n] = [int(xs[s].min()), int(ys[s].min()), int(xs[s].max()), int(ys[s].max()), int(s.sum())]
    rows = {}
    for y in range(r["bbox"][1], r["bbox"][3] + 1, 10):
        xx = np.nonzero(m[y])[0]
        rows[y] = [int(xx.min()), int(xx.max())] if len(xx) else None
    cols_ = {}
    for x in range(r["bbox"][0], r["bbox"][2] + 1, 15):
        yy = np.nonzero(m[:, x])[0]
        cols_[x] = [int(yy.min()), int(yy.max())] if len(yy) else None
    r["rows"] = rows
    r["cols"] = cols_
    out[v] = r
result = out
