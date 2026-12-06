---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/study_tools.py"
lines: 333
---
> Код из `rstudio-skills/replicate-mode/scripts/study_tools.py` (2026-12-06, 62ff3a5, 333 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```python
"""Study helpers for replicate-mode. Every number is measured from the reference (tag M). py -X utf8 study_tools.py <cmd> ...
  start   --ref REF [--regions regions.json] [--source FILE] [--identity identity.json]   all at once: capture setting, proposed
          regions, dossier, row-file suggestions and a draft identity.json (never overwrites regions or identity files)
  dossier --ref REF --regions regions.json     markdown block for study.md: palette, region boxes, line widths, text heights
  font    --ref REF --box x0,y0,x1,y1 --text T ranks installed fonts by ink-mask IoU against the box, prints the top 5
  trace   --ref REF --box x0,y0,x1,y1 --out shapes.json   dark and light shapes as simplified polygons (geometry only)
  regions --ref REF --out regions.json         proposes named regions (text1.., flat1.., grid cells) for review and renaming"""
import argparse, glob, json, os, sys, time
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

BORDER, MIN_PX = 4, 400  # replicate_gate.py K["BORDER"], K["MIN_REGION_PX"]


def load_gray(path):
    rgb = np.asarray(Image.open(path).convert("RGB"))
    return rgb, cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)


def ink(gray):
    """Dark mask by Otsu threshold; returns (mask, threshold)."""
    t, _ = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return gray < t, int(t)


def parse_box(s, w, h):
    x0, y0, x1, y1 = [int(v) for v in s.split(",")]
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    if x1 <= x0 or y1 <= y0:
        sys.exit("empty box %s" % s)
    return x0, y0, x1, y1


def line_width(mask):
    """Median stroke width: 2 * distance-to-background on the stroke ridge, minus 1."""
    if mask.sum() == 0:
        return None
    dt = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    ridge = (dt > 0) & (dt >= cv2.dilate(dt, np.ones((3, 3), np.uint8)))
    return round(float(np.median(2 * dt[ridge] - 1)), 1)


def blob_heights(mask, min_area=30):
    n, _, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    return [int(s[3]) for s in st[1:] if s[4] >= min_area]


# ---- dossier ----

MERGE = 6  # palette clusters this close on every channel are one colour (median cut splits big flat areas)


def palette(rgb, colors):
    """[(rgb, share)] largest first, with near-duplicate clusters merged into their count-weighted mean."""
    q = Image.fromarray(rgb).quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    pal = np.array(q.getpalette()[:3 * colors]).reshape(-1, 3).astype(float)
    counts = np.bincount(np.asarray(q).ravel(), minlength=len(pal))[:len(pal)].astype(float)
    groups = []  # [sum of rgb*count, count]
    for i in np.argsort(-counts):
        if not counts[i]:
            continue
        g = next((g for g in groups if np.abs(g[0] / g[1] - pal[i]).max() <= MERGE), None)
        if g:
            g[0] += pal[i] * counts[i]; g[1] += counts[i]
        else:
            groups.append([pal[i] * counts[i], counts[i]])
    total = counts.sum()
    return sorted(((tuple(int(round(v)) for v in s / n), n / total) for s, n in groups), key=lambda x: -x[1])


def dossier(a):
    rgb, gray = load_gray(a.ref)
    h, w = gray.shape
    out = ["### Dossier (measured by study_tools.py from %s, %dx%d)" % (os.path.basename(a.ref), w, h), "", "Palette (clusters within %d levels merged):" % MERGE]
    for c, share in palette(rgb, a.colors):
        out.append("- #%02x%02x%02x %.1f%% M" % (*c, 100 * share))
    dark, t = ink(gray)
    out += ["", "Ink threshold %d M; whole-image median line width %s px M" % (t, line_width(dark)), "",
            "| region | box | mean luma | ink % | median line width px | median text height px |", "|---|---|---|---|---|---|"]
    for r in json.load(open(a.regions, encoding="utf-8")):
        if "box" not in r:
            out.append("| %s | (polygon/mask, skipped) | | | | |" % r.get("name"))
            continue
        x0, y0, x1, y1 = r["box"]
        g, m = gray[y0:y1, x0:x1], dark[y0:y1, x0:x1]
        hs = blob_heights(m)
        out.append("| %s | %s M | %.1f M | %.1f M | %s M | %s M |" % (r["name"], list(r["box"]), g.mean(), 100 * m.mean(),
                   line_width(m), int(np.median(hs)) if hs else "-"))
    print("\n".join(out))


# ---- font ----

MISSING = "\U0010FFFD"  # never in a font, so it draws .notdef


def render(font, text):
    l, t, r, b = font.getbbox(text)
    im = Image.new("L", (r - l + 4, b - t + 4), 0)
    ImageDraw.Draw(im).text((2 - l, 2 - t), text, fill=255, font=font)
    return np.asarray(im) > 127


def has_glyphs(font, text):
    notdef = render(font, MISSING)
    for c in text:
        if c.isspace():
            continue
        g = render(font, c)
        if not g.any() or (g.shape == notdef.shape and np.array_equal(g, notdef)):
            return False
    return True


def fit_mask(mask, w, h):
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return None
    crop = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8) * 255
    return cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA) > 127


def roblox_font_dir():
    """Roblox Studio's own fonts (content/fonts of the newest installed version), so Roblox UI text ranks against real Roblox faces."""
    dirs = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions", "*", "content", "fonts"))
    return max(dirs, key=os.path.getmtime) if dirs else None
def font_files():
    roots = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")]
    rb = roblox_font_dir()
    if rb:
        roots.insert(0, rb)
    return sorted(f for root in roots for e in ("ttf", "otf", "ttc") for f in glob.glob(os.path.join(root, "*." + e)))


def rank_fonts(ref, box, text, size=64, light=False):
    _, gray = load_gray(ref)
    x0, y0, x1, y1 = parse_box(box, gray.shape[1], gray.shape[0])
    m, t = ink(gray[y0:y1, x0:x1])
    if light:  # ours: white text (often with a dark outline) on a dark bar; the glyphs are the bright pixels
        m = gray[y0:y1, x0:x1] > max(t, 200)
    n, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=8)
    edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    m &= ~np.isin(lab, edge[edge > 0])  # drop frames and art cut by the box edge
    ys, xs = np.nonzero(m)
    if not len(xs):
        sys.exit("no ink in the box")
    target = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    th, tw = target.shape
    scores = []
    for path in font_files():
        for idx in range(16):  # .ttc collections hold several faces
            try:
                f = ImageFont.truetype(path, size, index=idx)
            except OSError:
                break
            try:
                if not has_glyphs(f, text):
                    continue
                cand = fit_mask(render(f, text), tw, th)
            except Exception:  # broken or bitmap-only font
                continue
            if cand is not None:
                iou = (cand & target).sum() / max((cand | target).sum(), 1)
                scores.append((float(iou), "%s %s" % f.getname(), "%s#%d" % (os.path.basename(path), idx)))
            if not path.lower().endswith(".ttc"):
                break
    scores.sort(reverse=True)
    return scores


def font_cmd(a):
    t = time.time()
    scores = rank_fonts(a.ref, a.box, a.text, light=a.light)
    print("font match for %r in box %s (IoU of ink masks after fitting the bounding box; %d faces in %.1f s):" % (a.text, a.box, len(scores), time.time() - t))
    for s, name, file in scores[:a.top]:
        print("  %.3f M  %s  (%s)" % (s, name, file))


# ---- trace ----

def trace(ref, box, eps=1.0, min_area=4):
    _, gray = load_gray(ref)
    x0, y0, x1, y1 = parse_box(box, gray.shape[1], gray.shape[0])
    dark, t = ink(gray[y0:y1, x0:x1])
    doc = {"ref": os.path.basename(ref), "box": [x0, y0, x1, y1], "threshold": t, "eps": eps, "dark": [], "light": []}
    for key, m in (("dark", dark), ("light", ~dark)):
        cs, hier = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        for c, hh in zip(cs, hier[0] if hier is not None else []):
            area = cv2.contourArea(c)
            if hh[3] != -1 or area < min_area:  # CCOMP top level = outer boundary of every shape, nested ones included
                continue
            p = cv2.approxPolyDP(c, eps, True).reshape(-1, 2) + [x0, y0]
            doc[key].append({"area": round(float(area), 1), "polygon": p.tolist()})
        doc[key].sort(key=lambda s: -s["area"])
    return doc


def trace_cmd(a):
    doc = trace(a.ref, a.box)
    json.dump(doc, open(a.out, "w", encoding="utf-8"))
    print("%s: %d dark, %d light shapes, threshold %d M, simplified at %s px (record both in study.md)" % (a.out, len(doc["dark"]), len(doc["light"]), doc["threshold"], doc["eps"]))


# ---- regions ----

def big_enough(b, w, h):
    x0, y0, x1, y1 = b
    return max(0, min(x1, w) - BORDER - max(x0, BORDER)) * max(0, min(y1, h) - BORDER - max(y0, BORDER)) >= MIN_PX


def propose_regions(ref, grid=3):
    _, gray = load_gray(ref)
    h, w = gray.shape
    dark, _ = ink(gray)
    out, taken = [], np.zeros((h, w), bool)

    # text-like: glyph-sized dark blobs on a clean light ground, merged into lines by a closing
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark.astype(np.uint8), 8)
    small = np.zeros(n, bool)
    for i in np.nonzero((st[:, 3] >= 8) & (st[:, 3] <= h // 12) & (st[:, 2] <= w // 12) & (st[:, 4] >= 20))[0]:  # background (label 0) fails the height test
        x, y, bw, bh, _ = st[i]
        p = max(bh // 2, 3)
        ys, xs = slice(max(y - p, 0), y + bh + p), slice(max(x - p, 0), x + bw + p)
        small[i] = (dark[ys, xs] & (lab[ys, xs] != i)).mean() < 0.05  # tone dots and hatching have dark neighbours
    hs = np.median(st[small, 3]) if small.any() else 10
    k = max(3, int(hs * 0.6))
    glyphs = small[lab]
    merged = cv2.morphologyEx(glyphs.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    m2, lab2, st2, _ = cv2.connectedComponentsWithStats(merged, 8)
    for i in range(1, m2):
        x, y, bw, bh, _ = st2[i]
        parts = np.unique(lab[(lab2 == i) & glyphs])
        other = (dark & ~glyphs)[y:y + bh, x:x + bw].mean()
        if len(parts) >= 3 and other < 0.05 and bw * bh <= h * w // 20:
            b = [max(int(x) - 4, 0), max(int(y) - 4, 0), min(int(x + bw) + 4, w), min(int(y + bh) + 4, h)]
            if big_enough(b, w, h):
                out.append({"name": "text%d" % (sum(r["name"].startswith("text") for r in out) + 1), "box": b})
                taken[b[1]:b[3], b[0]:b[2]] = True

    # flat: large areas of low local spread
    g = gray.astype(np.float32)
    mu = cv2.blur(g, (15, 15))
    sd = np.sqrt(np.maximum(cv2.blur(g * g, (15, 15)) - mu * mu, 0))
    flat = cv2.morphologyEx((sd < 4).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    m3, _, st3, _ = cv2.connectedComponentsWithStats(flat, 4)
    nf = 0
    for i in np.argsort(-st3[1:, 4]) + 1:
        x, y, bw, bh, area = st3[i]
        if area < h * w // 50:
            break
        nf += 1
        out.append({"name": "flat%d" % nf, "box": [int(x), int(y), int(x + bw), int(y + bh)]})
        taken[y:y + bh, x:x + bw] = True

    # the rest: grid cells not already mostly covered
    for r in range(grid):
        for c in range(grid):
            b = [w * c // grid, h * r // grid, w * (c + 1) // grid, h * (r + 1) // grid]
            if taken[b[1]:b[3], b[0]:b[2]].mean() < 0.5 and big_enough(b, w, h):
                out.append({"name": "grid_r%dc%d" % (r, c), "box": b})
    return out


def regions_cmd(a):
    regs = propose_regions(a.ref)
    json.dump(regs, open(a.out, "w", encoding="utf-8"), indent=1)
    print("%s: %d regions (%s); review and rename before qualify" % (a.out, len(regs), ", ".join(r["name"] for r in regs)))


def start_cmd(a):
    """The study's measured first draft in one call: the capture setting, proposed regions (never overwriting a regions.json) and the dossier."""
    import subprocess
    gate = os.path.join(os.path.dirname(os.path.abspath(__file__)), "replicate_gate.py")
    p = subprocess.run([sys.executable, "-X", "utf8", "-I", gate, "estimate-capture", "--image", a.source or a.ref], capture_output=True, text=True, encoding="utf-8")
    print("capture (estimate-capture --image %s): %s M" % (a.source or a.ref, (p.stdout.strip().splitlines() or ["?"])[-1] if p.returncode == 0 else "FAILED " + (p.stdout + p.stderr).strip()[-300:]))
    if os.path.exists(a.regions):
        print("%s exists; using it as it is" % a.regions)
    else:
        regions_cmd(argparse.Namespace(ref=a.ref, out=a.regions))
    print()
    dossier(argparse.Namespace(ref=a.ref, regions=a.regions, colors=a.colors))
    rgb, gray = load_gray(a.ref)
    lossless = p.returncode == 0 and (p.stdout.strip().splitlines() or [""])[-1].startswith("none")
    for line in suggestions(rgb, gray, lossless):
        print(line)
    if os.path.exists(a.identity):
        print("%s exists; using it as it is" % a.identity)
    else:
        json.dump(identity_draft(rgb, a.ref, a.identity), open(a.identity, "w", encoding="utf-8"), indent=1)
        print("%s: draft identity checks (main colours by share). Edit them to the 5-15 things that make this look, then: identity.py freeze" % a.identity)


def suggestions(rgb, gray, lossless):
    """Which extra row files and build lanes fit this reference. Advice only."""
    out = []
    sat = rgb.max(axis=2).astype(int) - rgb.min(axis=2)
    if (sat < 20).mean() > 0.95:  # screentone is grey, so no test on the luma extremes
        out.append("suggest: black-and-white (manga, comic, lineart), so qualify with --rows rows_manga.py")
    if lossless:
        out.append("suggest: a lossless reference, so qualify with --rows rows_rim.py to catch 1-px side faces and corner nubs")
    out.append("suggest: for flat pictograms or type with no installed font scoring IoU >= 0.8 (font), trace the shapes (trace) instead of drawing primitives")
    return out


def identity_draft(rgb, ref, spec):
    rel = os.path.relpath(os.path.abspath(ref), os.path.dirname(os.path.abspath(spec)))
    checks = [{"name": "colour%d_share" % (i + 1), "kind": "share", "where": {"colour": list(c), "within": 10}, "ref": rel, "tol": 0.02}
              for i, (c, share) in enumerate(palette(rgb, 8)[:4]) if share >= 0.03]
    return {"checks": checks}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("start"); p.add_argument("--ref", required=True); p.add_argument("--regions", default="regions.json")
    p.add_argument("--source", help="the original file, if refs\\ holds a converted copy"); p.add_argument("--colors", type=int, default=8)
    p.add_argument("--identity", default="identity.json"); p.set_defaults(fn=start_cmd)
    p = sp.add_parser("dossier"); p.add_argument("--ref", required=True); p.add_argument("--regions", required=True)
    p.add_argument("--colors", type=int, default=8); p.set_defaults(fn=dossier)
    p = sp.add_parser("font"); p.add_argument("--ref", required=True); p.add_argument("--box", required=True)
    p.add_argument("--text", required=True); p.add_argument("--top", type=int, default=5)
    p.add_argument("--light", action="store_true", help="white text on a dark ground"); p.set_defaults(fn=font_cmd)
    p = sp.add_parser("trace"); p.add_argument("--ref", required=True); p.add_argument("--box", required=True)
    p.add_argument("--out", required=True); p.set_defaults(fn=trace_cmd)
    p = sp.add_parser("regions"); p.add_argument("--ref", required=True); p.add_argument("--out", required=True)
    p.set_defaults(fn=regions_cmd)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
```
