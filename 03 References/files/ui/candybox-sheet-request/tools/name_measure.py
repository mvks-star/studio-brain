import sys, os, json, shutil
sys.path.insert(0, os.path.expanduser(r"~\.claude\skills\stud-voxel-creatures\vendor"))
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
NAMES = {
    "01": "window_full", "02": "header", "03": "body", "04": "button_wide", "05": "button_wide_pressed",
    "06": "button_small", "07": "tab", "08": "tile_square", "09": "card", "10": "panel_wide",
    "11": "slot_hotbar", "12": "ring_big", "13": "button_square", "14": "pill", "15": "bar_track",
    "16": "badge_round", "17": "checker_tile", "18": "glyph_x", "19": "glyph_plus", "20": "bar_with_fill",
}
res = {}
for num, name in NAMES.items():
    im = Image.open(os.path.join(src, num + ".png")).convert("RGBA")
    W, H = im.size
    p = im.load()
    def solid(x, y): return p[x, y][3] > 200
    def bright(x, y): return p[x, y][3] > 200 and p[x, y][0] > 150
    my, mx = H // 2, W // 2
    # border = from the first solid pixel to the first bright fill pixel, on the middle row / column
    lx = next((x for x in range(W) if solid(x, my)), 0)
    lf = next((x for x in range(lx, W) if bright(x, my)), lx)
    ty = next((y for y in range(H) if solid(mx, y)), 0)
    tf = next((y for y in range(ty, H) if bright(mx, y)), ty)
    border = max(lf - lx, tf - ty)
    # corner: on the row just inside the top border, where does the fill start?
    row = min(H - 1, tf + 1)
    cf = next((x for x in range(W) if bright(x, row)), lf)
    m = max(cf, lf, tf) + max(3, border // 2)
    m = min(m, W // 2 - 1, H // 2 - 1)
    shutil.copy(os.path.join(src, num + ".png"), os.path.join(dst, name + ".png"))
    res[name] = {"size": [W, H], "border": border, "slice": [m, m, W - m, H - m]}
json.dump(res, open(os.path.join(dst, "slices.json"), "w"), indent=1)
for k, v in res.items(): print(k, v)
