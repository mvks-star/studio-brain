import sys, json, os
sys.path.insert(0, os.path.expanduser(r"~\.claude\skills\stud-voxel-creatures\vendor"))
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert("RGB")
W, H = im.size
px = im.load()

# Unmix grey foreground from magenta (255,0,255): R = aV + (1-a)255, G = aV, B = aV + (1-a)255
rgba = Image.new("RGBA", (W, H))
rp = rgba.load()
alpha = [[0] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]
        k = ((r - g) + (b - g)) / 2.0
        a = 1.0 - max(0.0, min(255.0, k)) / 255.0
        if a < 0.04:
            rp[x, y] = (0, 0, 0, 0)
            continue
        v = int(max(0, min(255, g / a)))
        rp[x, y] = (v, v, v, int(a * 255))
        alpha[y][x] = 1 if a > 0.5 else 0

# connected components on the solid mask
seen = [[False] * W for _ in range(H)]
boxes = []
for y in range(H):
    for x in range(W):
        if alpha[y][x] and not seen[y][x]:
            stack = [(x, y)]
            seen[y][x] = True
            x0 = x1 = x; y0 = y1 = y; n = 0
            while stack:
                cx, cy = stack.pop(); n += 1
                if cx < x0: x0 = cx
                if cx > x1: x1 = cx
                if cy < y0: y0 = cy
                if cy > y1: y1 = cy
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < W and 0 <= ny < H and alpha[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            if n > 400:
                boxes.append([x0, y0, x1, y1, n])

# merge boxes that overlap (e.g. a ring and its centre)
merged = True
while merged:
    merged = False
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a[0] <= b[2] + 2 and b[0] <= a[2] + 2 and a[1] <= b[3] + 2 and b[1] <= a[3] + 2:
                boxes[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]), a[4] + b[4]]
                boxes.pop(j); merged = True; break
        if merged: break

boxes.sort(key=lambda b: (b[1] // 60, b[0]))
info = []
for i, (x0, y0, x1, y1, n) in enumerate(boxes, 1):
    pad = 3
    box = (max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad + 1), min(H, y1 + pad + 1))
    crop = rgba.crop(box)
    name = f"{i:02d}.png"
    crop.save(os.path.join(out, name))
    info.append({"file": name, "box": list(box), "size": [crop.width, crop.height]})

# preview on dark and light backgrounds with numbers
from PIL import ImageDraw
prev = Image.new("RGBA", (W, H * 2), (40, 40, 48, 255))
light = Image.new("RGBA", (W, H), (200, 220, 240, 255))
prev.paste(light, (0, H))
for top in (0, H):
    prev.alpha_composite(rgba, (0, top))
d = ImageDraw.Draw(prev)
for it in info:
    x0, y0 = it["box"][0], it["box"][1]
    d.rectangle([x0, y0, it["box"][2], it["box"][3]], outline=(255, 200, 0, 255))
    d.text((x0 + 4, y0 + 2), it["file"][:2], fill=(255, 220, 0, 255))
prev.save(os.path.join(out, "_preview.png"))
json.dump(info, open(os.path.join(out, "_boxes.json"), "w"), indent=1)
print(len(info), "pieces")
