# Key a generated element sheet (solid #00FF00 or #FF00FF background) and cut it into 9-slice PNGs.
# usage: python -I key_slice.py <sheet.png> <out_dir> [--names a,b,c] [--min-area 1500]
# Output: <name>.png per element (RGBA, trimmed, <=1024 px), slices.json (size, SliceCenter, border),
#         _contact.png (all elements on grey + the SliceCenter box drawn in red) to check by eye.
# Method: key colour = median of the sheet border; background = pixels near the key AND connected to the
# border (flood from the edges, so a green button inside a black outline is never eaten); edge pixels
# within 3 px of the background get alpha from the spill (unmix), colour = (C - (1-a)K) / a.
import sys, os, json, argparse
import numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument("sheet"); ap.add_argument("out")
ap.add_argument("--names", default="")
ap.add_argument("--min-area", type=int, default=1500)
ap.add_argument("--tol", type=float, default=90.0, help="RGB distance to the key that still counts as background")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

img = cv2.imread(a.sheet, cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32)  # RGB
H, W, _ = img.shape
border = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]])
K = np.median(border, axis=0)
print("key colour", K.round())

dist = np.linalg.norm(img - K, axis=2)
near = (dist < a.tol).astype(np.uint8)
# flood from every border pixel that is near the key
n, lab = cv2.connectedComponents(near, connectivity=4)
edge_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge_labels))
# holes of key colour fully inside an element (e.g. inside a ring) also become background if big
fg = ~bg

# alpha: 1 inside, unmix on the rim (3 px band next to the background)
alpha = fg.astype(np.float32)
band = cv2.dilate(bg.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool) & fg
ki = int(np.argmax(K))  # dominant channel of the key
others = [c for c in range(3) if c != ki]
if K[ki] - K[others].max() > 100:  # green-ish or single-channel key
    spill_full = K[ki] - K[others].max()
    s = img[:, :, ki] - img[:, :, others].max(axis=2)
else:  # magenta: R and B high, G low
    g = 1
    spill_full = min(K[0], K[2]) - K[g]
    s = np.minimum(img[:, :, 0], img[:, :, 2]) - img[:, :, g]
av = np.clip(1.0 - s / max(spill_full, 1), 0, 1)
alpha[band] = av[band]
rgb = img.copy()
safe = np.maximum(alpha, 1e-3)[..., None]
un = (img - (1 - alpha)[..., None] * K) / safe
rgb[band] = np.clip(un[band], 0, 255)
# no global despill: it would eat lime-green buttons. Sheets with green elements use the magenta key.
alpha[bg] = 0
rgba = np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)

# components of the solid mask
solid = (alpha > 0.5).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(solid, connectivity=8)
boxes = [stats[i] for i in range(1, n) if stats[i][4] >= a.min_area]
# merge boxes that overlap (glyph inside a button etc.)
def ov(p, q): return not (p[0] + p[2] < q[0] or q[0] + q[2] < p[0] or p[1] + p[3] < q[1] or q[1] + q[3] < p[1])
bx = [list(b[:4]) for b in boxes]
changed = True
while changed:
    changed = False
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            if ov(bx[i], bx[j]):
                x0 = min(bx[i][0], bx[j][0]); y0 = min(bx[i][1], bx[j][1])
                x1 = max(bx[i][0] + bx[i][2], bx[j][0] + bx[j][2]); y1 = max(bx[i][1] + bx[i][3], bx[j][1] + bx[j][3])
                bx[i] = [x0, y0, x1 - x0, y1 - y0]; bx.pop(j); changed = True; break
        if changed: break
# reading order: rows (by centre y, 40 px bands) then x
bx.sort(key=lambda b: (round((b[1] + b[3] / 2) / 60), b[0]))
names = [s for s in a.names.split(",") if s] if a.names else []

def insets(el):
    """Find the 9-slice insets: from each side, the first column/row after which every line equals the middle one."""
    al = el[:, :, 3].astype(np.float32); c = el[:, :, :3].astype(np.float32)
    h, w = al.shape
    prem = c * (al[..., None] / 255.0)
    # The stretched centre must be uniform: take the LONGEST run of columns that all match the run's first
    # column (blurred to ignore JPEG noise / fine texture). A diagonal gloss streak then stays in a fixed
    # side part instead of being smeared. Rows the same way, inside that column run.
    # border thickness: dark run from the left edge on the middle row (capped: an all-dark element)
    row = c[h // 2]; a_ = al[h // 2]; bt = 0
    for x in range(w):
        if a_[x] > 128 and row[x].max() < 70: bt += 1
        elif bt: break
    bt = int(min(bt, 0.08 * min(w, h) + 2))
    # Centre columns: skip the border + bevel, and skip a bright gloss STREAK (diagonal slash) so it stays in a
    # fixed side part instead of being smeared; the centre = the longest streak-free run.
    lum = (c * (al[..., None] / 255.0)).mean(axis=2)
    top = lum[int(h * 0.15): int(h * 0.6)]
    bcol = top.mean(axis=0)
    pad = max(2 * bt, int(0.03 * w))
    inner = np.arange(pad, w - pad)
    base = np.median(bcol[inner]) if len(inner) else 0
    streak = bcol > base + 12
    streak[:pad] = False; streak[w - pad:] = False
    # a gloss streak is wide; thin bright lines (an inner ring's bevel) are not streaks
    x = 0
    while x < w:
        if streak[x]:
            e = x
            while e < w and streak[e]: e += 1
            if e - x < 0.04 * w: streak[x:e] = False
            x = e
        else: x += 1
    streak = cv2.dilate(streak.astype(np.uint8)[None, :], np.ones((1, 15), np.uint8))[0].astype(bool)
    best = (pad, pad); s = None
    for x in list(inner) + [w - pad]:
        good = x < w - pad and not streak[x]
        if good and s is None: s = x
        if not good and s is not None:
            if x - s > best[1] - best[0]: best = (s, x)
            s = None
    cs, ce = best
    rpad = max(2 * bt, int(0.22 * h))
    rs, re_ = rpad, h - rpad
    if not streak[inner].any():
        # no gloss streak (dark panels, insets, slots with an inner ring): centre = the longest run of columns
        # that match the run's first column, rows grown from the middle row the same way
        sm = cv2.GaussianBlur(prem, (0, 0), 1.5)
        cols = [sm[h // 5: h - h // 5, x] for x in range(w)]
        bestc = (0, 0); s0 = 0
        for i in range(1, w + 1):
            if i == w or np.abs(cols[i] - cols[s0]).mean() > 5.0:
                if i - s0 > bestc[1] - bestc[0]: bestc = (s0, i)
                s0 = i
        cs, ce = bestc
        rows_ = [sm[y, cs:ce] for y in range(h)]
        m = h // 2; rs, re_ = m, m + 1
        while rs > 1 and np.abs(rows_[rs - 1] - rows_[m]).mean() <= 5.0: rs -= 1
        while re_ < h - 1 and np.abs(rows_[re_] - rows_[m]).mean() <= 5.0: re_ += 1
    L, R, T, B = cs, w - ce, rs, h - re_
    ok = (ce - cs) >= max(4, 0.08 * w) and (re_ - rs) >= 2
    return ok, [int(L), int(T), int(w - R), int(h - B)], bt

meta = {}
contact = []
for i, (x, y, w, h) in enumerate(bx):
    pad = 2
    x0, y0 = max(0, x - pad), max(0, y - pad); x1, y1 = min(W, x + w + pad), min(H, y + h + pad)
    el = rgba[y0:y1, x0:x1].copy()
    name = names[i] if i < len(names) else f"el_{i:02d}"
    sc = 1.0
    if max(el.shape[:2]) > 1024:
        sc = 1024 / max(el.shape[:2]); el = cv2.resize(el, (int(el.shape[1] * sc), int(el.shape[0] * sc)), interpolation=cv2.INTER_AREA)
    ok, rect, bt = insets(el)
    cv2.imwrite(os.path.join(a.out, name + ".png"), el[:, :, [2, 1, 0, 3]])
    meta[name] = {"size": [el.shape[1], el.shape[0]], "slice": ok, "SliceCenter": rect if ok else None, "border_px": bt, "box_on_sheet": [int(x), int(y), int(w), int(h)]}
    vis = el.copy()
    bgc = np.full(vis.shape[:2] + (3,), 120, np.uint8)
    al = vis[:, :, 3:4] / 255.0
    comp = (vis[:, :, :3] * al + bgc * (1 - al)).astype(np.uint8)
    if ok:
        cv2.rectangle(comp, (rect[0], rect[1]), (rect[2], rect[3]), (255, 0, 0), 1)
    cv2.putText(comp, name, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    contact.append(comp)
    print(name, meta[name])

json.dump(meta, open(os.path.join(a.out, "slices.json"), "w"), indent=1)
# contact sheet: stack with 10 px gaps, wrap at 1400 px
rows, cur, cw, chh = [], [], 0, 0
for c in contact:
    if cw + c.shape[1] + 10 > 1400 and cur:
        rows.append((cur, chh)); cur, cw, chh = [], 0, 0
    cur.append(c); cw += c.shape[1] + 10; chh = max(chh, c.shape[0])
if cur: rows.append((cur, chh))
sheet = np.full((sum(h + 10 for _, h in rows) + 10, 1410, 3), 60, np.uint8)
yy = 10
for cur, h in rows:
    xx = 10
    for c in cur:
        sheet[yy:yy + c.shape[0], xx:xx + c.shape[1]] = c; xx += c.shape[1] + 10
    yy += h + 10
cv2.imwrite(os.path.join(a.out, "_contact.png"), sheet[:, :, ::-1])
