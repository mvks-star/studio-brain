import sys, os, json
sys.path.insert(0, os.path.expanduser(r"~\.claude\skills\stud-voxel-creatures\vendor"))
from PIL import Image

D = sys.argv[1]
gpt = Image.open(os.path.join(D, "sheet-chatgpt-all.png")).convert("RGB")
gem = Image.open(os.path.join(D, "sheet-gemini-3-cards.png")).convert("RGB")
masters = {k: Image.open(os.path.join(D, "slices", k + ".png")).convert("RGBA") for k in ("button_wide", "card", "tile_square", "header", "body")}

def rows(img, box, ts):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    out = []
    for t in ts:
        y = int(y0 + h * t)
        r = g = b = n = 0
        for x in range(int(x0 + w * 0.25), int(x0 + w * 0.75)):
            for dy in (-1, 0, 1):
                c = img.getpixel((x, y + dy))
                if len(c) == 4 and c[3] < 200: continue
                r += c[0]; g += c[1]; b += c[2]; n += 1
        out.append((r / n, g / n, b / n))
    return out

TS = (0.18, 0.5, 0.82)
def palette(img, box, master):
    col = rows(img, box, TS)
    m = masters[master]
    grey = rows(m, (0, 0, m.width, m.height), TS)
    stops = []
    for (r, g, b), (v, _, _) in zip(col, grey):
        k = max(v, 1) / 255
        stops.append("#%02X%02X%02X" % tuple(int(min(255, c / k)) for c in (r, g, b)))
    return stops

P = {}
for name, box in {"Green": (21, 381, 231, 457), "Blue": (245, 381, 455, 457), "Orange": (469, 381, 661, 457), "Pink": (676, 381, 866, 457),
                  "Purple": (882, 381, 1070, 457), "Red": (1087, 381, 1291, 457), "Grey": (1309, 381, 1515, 457)}.items():
    P["Button" + name] = palette(gpt, box, "button_wide")
for name, box in {"Pink": (605, 660, 728, 798), "Orange": (739, 660, 862, 798), "Purple": (872, 660, 994, 798), "Blue": (1003, 660, 1125, 798),
                  "Teal": (1133, 660, 1255, 798), "Green": (1263, 660, 1385, 798), "Yellow": (1393, 660, 1513, 798)}.items():
    P["Tile" + name] = palette(gpt, box, "tile_square")
for name, box in {"Pink": (612, 126, 884, 298), "Orange": (907, 126, 1181, 298), "Grey": (18, 332, 291, 493), "Blue": (315, 332, 588, 493),
                  "Brown": (611, 332, 884, 493), "Purple": (907, 332, 1181, 493)}.items():
    P["Card" + name] = palette(gem, box, "card")
P["Header"] = palette(gpt, (402, 22, 648, 90), "header")
P["Body"] = palette(gpt, (668, 20, 910, 215), "body")
json.dump(P, open(os.path.join(D, "slices", "gradients.json"), "w"), indent=1)
for k, v in P.items(): print(k, v)
