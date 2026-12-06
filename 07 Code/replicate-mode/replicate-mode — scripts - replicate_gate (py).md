---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/replicate_gate.py"
lines: 1740
---
> Код из `rstudio-skills/replicate-mode/scripts/replicate_gate.py` (2026-12-06, 62ff3a5, 1740 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```python
"""replicate_gate.py: the measuring gate for replicate-mode.

Based on Replicate Mode by 4ghouls (see ../SOURCE.md). It re-derives every tolerance from each new reference.
Needs Python 3.11+, numpy, Pillow and opencv-python (owner's PC: %LOCALAPPDATA%\\Programs\\Python312\\python.exe).

  qualify  --ref REF.png --out GATE [--heldout T1.png] [--regions regions.json] [--capture none|h264:QP|jpeg:Q|webp:Q[,guess][,soft=S][,noise=N]]
           soft and noise are the reference's own, measured by estimate-capture from the reference alone; they go only into the candidate's capture.
  estimate-capture (--video V --time T --ref REF.png | --image FILE)
           Prints the --capture setting to use, worked out from the source file. Do this before qualify.
           Builds positives and negatives from REF, freezes a tolerance for every row, and decides which rows may gate.
  check    --gate GATE --cand WORK.png --label E1 --out DIR [--base DIR/E0.json] [--title "..."] [--note "..."]
           [--method-change "what changed" --method-rows row,row]
           [--verbose] [--rating board.png]  Measures a candidate. Writes DIR/<label>.json and DIR/<label>_board.png. Exit 0 = every gate row passes.
           Prints a short summary; the full detail is in the JSON. --verbose prints the long listing.
  pass     --job job.json --label E1 --note "what changed and why" [--base E0] [--method-change "..." --method-rows row,row] [--verbose]
           One Worker pass: captures and checks every state in job.json, appends one line to work_log.md, reports KEEP or NOT KEPT
           (kept only if kept in every state). It reverts nothing. Exit 0 all pass, 2 any row fails, 3 any state UNMEASURED.
           job.json: {"states": [{"name", "gate", "capture", "output", "base"?}], "out"?, "work_log"?, "capture_timeout"?}. Paths are relative to job.json.
           capture and output take {label} {state}; capture also takes {output}; output must contain {label}. --base E0 means <out>/<state>/E0.json.
  rating   --gate GATE --cand WORK.png --label E1 --out board.png [--title "..."]
           Writes the rating board: full REF and WORK, then 10 zoomed pairs.
  digest   --gate GATE      Prints the tolerance digest. Two qualify runs on the same inputs must print the same digest.
  revert   --job job.json --to E1   Restores the build files job.json lists ("files") from the snapshot pass took for that label.
  timing   --log work_log.md        Totals a job's seconds by phase (capture, check).
  status   --job job.json           Where a job stands: last pass, the kept label to build on, each state's gate and result. For resuming.
  check takes several --cand/--label pairs to grade many images in one run; the results equal checking them one at a time.

Exit codes: 0 pass, 2 fail, 3 UNMEASURED (a tool error, a size mismatch or a changed hash; never a pass).

Rules carried over from the package:
  - Tolerances come only from generated positives: 1.5 x their largest deviation, plus a small floor.
  - The held-out frame and the negatives never set a tolerance.
  - A row gates only if every positive and the held-out frame pass it and a matching negative fails it. A row whose reference set is empty or nearly so, or whose cut is within 20 levels of the region's median, never gates;
    nor does a row that a 50% error in the estimated softness or noise would move past its tolerance, nor a percentile row whose tolerance is finer
    than one step between the reference's own grey levels (one level of noise would decide it).
  - Verdict: GATE PASS only with 0 failing gate rows; anything else is GATE FAIL.
  - Keep rule: a candidate is kept only if no row that passed on the base now fails.
  - All cuts are fixed from the reference, so a change in one place can't move a percentile somewhere else. A capture model is the one exception: its encoder is not local, so the keep rule ignores new fails in regions more than 36 px from any changed pixel.
  - A row that fails three checks in a row in one lineage, without its ratio improving by at least 10%, needs a documented method change.
"""
import argparse, contextlib, ctypes, datetime, hashlib, io, json, os, pickle, re, shutil, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)  # same result on every run; the gate digest depends on it

K = {
    "TOL_FACTOR": 1.5, "BORDER": 4, "MIN_REGION_PX": 400, "SEED": 1108,
    "MIN_SET_PX": 16, "MIN_SET_SHARE": 0.02, "MIN_MARKS": 3, "MAX_SOFT": 1.0, "MAX_NOISE": 8.0, "BANDS": [0.7, 1.5, 3.0, 6.0, 12.0], "PCTS": [5, 25, 50, 75, 95], "TILES": [64, 32],
    "FLOOR": {"light.p": 0.5, "light.mean": 0.5, "light.share": 0.002, "detail": 0.02, "palette": 0.005, "mass": 0.5,
              "shape.iou": 0.01, "shape.area": 0.01, "shape.parts": 0.02, "edge": 0.01, "flow": 0.01, "local": 1.0,
              "marks": 0.02, "seam": 0.05, "exact": 0.25},
}
SHIFTS = [(2, 0), (-2, 0), (0, 2), (0, -2), (2, 2), (2, -2), (-2, 2), (-2, -2)]
MATCHING_NEGATIVES = {
    "light": ["darken10", "brighten10", "colour_cast", "value_mass_move", "flat_fill"],
    "detail": ["blur1.2", "blur3", "blur6", "flat_fill", "camo"],
    "palette": ["colour_cast", "darken10", "brighten10", "flat_fill"],
    "mass": ["value_mass_move", "flat_fill", "missing_element", "extra_element", "shift8", "hard_seams"],
    "shape": ["shape_swap", "mass_to_outline", "lines_to_blobs", "missing_element", "extra_element", "pillars", "value_mass_move", "shift8"],
    "edge": ["pillars", "hard_seams", "missing_element", "extra_element", "camo", "shift8", "blur6"],
    "flow": ["region_style_swap", "camo", "flat_fill"],
    "local": ["missing_element", "extra_element", "flat_fill", "value_mass_move", "pillars", "shape_swap"],
    "marks": ["confetti", "dark_specks", "missing_element", "extra_element", "lines_to_blobs"],
    "seam": ["pillars", "hard_seams"],
    "exact": ["shift4", "shift8", "darken10", "colour_cast", "missing_element", "camo"],
}
BLUR_IS_NEGATIVE = ("detail",)  # the package's one exception: blur 1.2 is a positive everywhere except the detail rows
SOFT_POSITIVES = ("blur1.2", "resample0.75", "resample0.5", "halfpixel")  # these soften the image, so the detail rows can't calibrate on them
EXTRAS = []  # row-family modules from qualify --rows; each has MATCHING, FLOOR, Rows(meter).measure(a) and negatives(ref, regions)


def load_extras(paths):
    import importlib.util
    for p in (paths or []) if not EXTRAS else []:
        s = importlib.util.spec_from_file_location("rows_%d" % len(EXTRAS), p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        MATCHING_NEGATIVES.update(m.MATCHING); K["FLOOR"].update(m.FLOOR); EXTRAS.append(m)
        SKIP_POSITIVES.update(getattr(m, "SKIP", {}))  # a family that exists to catch this damage can't calibrate on it


SKIP_POSITIVES = {f: SOFT_POSITIVES for f in BLUR_IS_NEGATIVE}  # family -> positives that are negatives for it


def skipped(fam, k):
    return k in SKIP_POSITIVES.get(fam, ())


CPP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cpp")


def fast_parts():
    """The C++ files that do the measuring, when built. They're part of the tool, so they're in its hash."""
    names = ["core_glue.py", "manga_glue.py", os.path.join("bin", "rg_core.dll"), os.path.join("bin", "rg_manga.dll"), os.path.join("bin", "opencv_world500.dll")]
    return [p for p in (os.path.join(CPP, n) for n in names) if os.path.isfile(p)]


def fast_backend(meter):
    """(core, extras) measuring in C++, or (None, []) to use the Python. RG_PURE=1 forces the Python. A row file with no C++ port keeps its Python Rows."""
    if os.environ.get("RG_PURE") == "1" or not os.path.isfile(os.path.join(CPP, "bin", "rg_core.dll")):
        return None, []
    sys.path.insert(0, CPP)
    try:
        import core_glue
        extras = []
        for m, rows in zip(EXTRAS, meter.extras):
            if os.path.basename(getattr(m, "__file__", "") or "") == "rows_manga.py" and os.path.isfile(os.path.join(CPP, "bin", "rg_manga.dll")):
                import manga_glue
                extras.append(manga_glue.FastRows(rows))
            else:
                extras.append(rows)
        return core_glue.CoreMeter(meter), extras
    finally:
        sys.path.pop(0)


def tool_hash(paths):
    me = sha(os.path.abspath(__file__))
    fast = fast_parts()
    if fast:
        me = hashlib.sha256((me + "".join(sha(p) for p in fast)).encode()).hexdigest()
    return hashlib.sha256((me + "".join(sha(p) for p in paths)).encode()).hexdigest() if paths else me


def idle():
    if os.name == "nt":  # the package runs its measuring jobs at Idle priority so they don't lag the machine
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x40)


TOOL_ERRORS = (cv2.error, ValueError, IndexError, KeyError, TypeError, OSError, json.JSONDecodeError)


def unmeasured(msg):
    print("UNMEASURED: " + msg)
    sys.exit(3)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(path):
    if not os.path.isfile(path):
        unmeasured("file not found: " + path)
    try:
        return np.asarray(Image.open(path).convert("RGB")).copy()
    except OSError as e:
        unmeasured("can't read %s: %s" % (path, e))


def colour_note(path):
    """Warns when the file says how to show its colours (an ICC profile that isn't sRGB, or a gamma other than sRGB's): viewers apply it,
    this tool reads the stored values, so the eye and the rows would compare different colours."""
    try:
        info = Image.open(path).info
    except OSError:
        return
    why = []
    if info.get("icc_profile"):
        try:
            from PIL import ImageCms
            desc = ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(info["icc_profile"]))).strip()
        except Exception:  # an unreadable profile is still a profile
            desc = "unreadable"
        if "srgb" not in desc.lower().replace(" ", ""):
            why.append("an ICC profile (%s)" % desc)
    if "gamma" in info and abs(float(info["gamma"]) - 1 / 2.2) > 0.01:
        why.append("a gamma of %.4g" % float(info["gamma"]))
    if why:
        print("WARNING: %s carries %s. Viewers apply it; this tool reads the stored values. Convert it to plain sRGB once before qualifying, "
              "and record that in refs/sources.md, so the rows and the eye compare the same colours." % (os.path.basename(path), " and ".join(why)))


def luma(a):
    a = a.astype(np.float64)
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


# ---- regions -------------------------------------------------------------------------------------------------------

def default_regions(h, w):
    out = []
    for r in range(3):
        for c in range(3):
            out.append({"name": "r%dc%d" % (r, c), "box": [w * c // 3, h * r // 3, w * (c + 1) // 3, h * (r + 1) // 3]})
    return out


def build_regions(spec, h, w, base_dir):
    border = np.zeros((h, w), bool)
    b = K["BORDER"]
    border[b:h - b, b:w - b] = True
    regions = {"all": border.copy()}
    seen = {"all"}
    for item in spec:
        name = item.get("name")
        if not name or name in seen:
            unmeasured("every region needs a unique name, got %r" % (name,))
        seen.add(name)
        m = np.zeros((h, w), np.uint8)
        if "box" in item:
            x0, y0, x1, y1 = item["box"]
            m[max(y0, 0):min(y1, h), max(x0, 0):min(x1, w)] = 1
        elif "polygon" in item:
            cv2.fillPoly(m, [np.array(item["polygon"], np.int32)], 1)
        elif "mask" in item:
            p = item["mask"] if os.path.isabs(item["mask"]) else os.path.join(base_dir, item["mask"])
            mk = np.asarray(Image.open(p).convert("L"))
            if mk.shape != (h, w):
                unmeasured("mask %s is %s, the reference is %s" % (p, mk.shape, (h, w)))
            m = (mk > 127).astype(np.uint8)
        else:
            unmeasured("region %s needs box, polygon or mask" % name)
        rm = m.astype(bool) & border
        if rm.sum() < K["MIN_REGION_PX"]:
            unmeasured("region %s has only %d px" % (name, rm.sum()))
        regions[name] = rm
    if len(regions) > 1:  # "all" is everything the job names, so a part left out of scope is never graded through it
        regions["all"] = np.logical_or.reduce([m for n, m in regions.items() if n != "all"])
    return regions


# ---- generated controls --------------------------------------------------------------------------------------------

def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def jpeg(a, q):
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, "JPEG", quality=q)
    buf.seek(0)
    return np.asarray(Image.open(buf).convert("RGB")).copy()


def shift(a, dx, dy):
    h, w = a.shape[:2]
    return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)


def clip8(a):
    return np.clip(np.rint(a), 0, 255).astype(np.uint8)


def capture_parts(model):
    """Splits 'jpeg:75,guess,soft=0.4,noise=1.2' into ('jpeg:75', 0.4, 1.2). None if it is malformed."""
    parts = (model or "").split(",")
    soft, noise = 0.0, 0.0
    for p in parts[1:]:
        m = re.fullmatch(r"(soft|noise)=(\d+(?:\.\d+)?)", p)
        if p == "guess":
            continue
        if not m:
            return None
        if m[1] == "soft":
            soft = float(m[2])
        else:
            noise = float(m[2])
    return parts[0], soft, noise


def lossy_of(model):
    """The compression alone. Tolerances, positives and negatives use only this: softness and noise never reach them."""
    return capture_parts(model)[0]


def valid_capture(model):
    parsed = capture_parts(model)
    if parsed is None or parsed[1] > K["MAX_SOFT"] or parsed[2] > K["MAX_NOISE"]:
        return False
    if parsed[0] == "none":
        return True
    m = re.fullmatch(r"(h264|jpeg|webp):(\d{1,3})", parsed[0])
    return bool(m) and (0 <= int(m[2]) <= 51 if m[1] == "h264" else 1 <= int(m[2]) <= 100)


def nearby_captures(model):
    """The capture setting is an estimate, so the settings either side of it count as positives."""
    if model == "none":
        return []
    kind, q = model.split(":")
    step, lo, hi = (3, 0, 51) if kind == "h264" else (7, 1, 100)
    return ["%s:%d" % (kind, min(hi, max(lo, int(q) + d))) for d in (-2 * step, -step, step, 2 * step)]


def capture(a, model):
    """Puts an image through the reference's capture: its softness, its noise (a fixed field, so local edits stay local), then its compression."""
    lossy, soft, noise = capture_parts(model or "none")
    if soft:
        a = blur(a, soft)
    if noise:
        a = clip8(a.astype(np.float64) + np.random.default_rng(K["SEED"]).normal(0, noise, a.shape))
    if lossy == "none":
        return a
    kind, q = lossy.split(":")
    if kind == "jpeg":
        return jpeg(a, int(q))
    if kind == "webp":
        buf = io.BytesIO()
        Image.fromarray(a).save(buf, "WEBP", quality=int(q))
        buf.seek(0)
        return np.asarray(Image.open(buf).convert("RGB")).copy()
    h, w = a.shape[:2]
    data, _ = encode_h264(a, q)
    return data[:h, :w]


def encode_h264(a, q):
    """One intra frame at a fixed QP. Returns the decoded frame and the size of the coded frame in bytes."""
    with tempfile.TemporaryDirectory() as d:
        src, vid, out = os.path.join(d, "i.png"), os.path.join(d, "v.h264"), os.path.join(d, "o.png")
        Image.fromarray(a).save(src)
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", "1", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p", "-c:v", "libx264", "-threads", "1", "-qp", str(q), "-f", "h264", vid], check=True, capture_output=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-frames:v", "1", out], check=True, capture_output=True)
        except OSError as e:
            unmeasured("the h264 capture needs ffmpeg on PATH: %s" % e)
        except subprocess.CalledProcessError as e:
            unmeasured("ffmpeg failed: %s" % e.stderr.decode("utf-8", "replace")[:200])
        return np.asarray(Image.open(out).convert("RGB")).copy(), os.path.getsize(vid)


def webp_is_lossless(path):
    with open(path, "rb") as f:
        data = f.read()
    pos = 12
    while pos + 8 <= len(data):
        tag, size = data[pos:pos + 4], int.from_bytes(data[pos + 4:pos + 8], "little")
        if tag == b"VP8L":
            return True
        if tag in (b"VP8 ", b"ANMF"):
            return False
        pos += 8 + size + (size & 1)
    return False


def sharp_stat(L):
    """How steep the steepest strong edges are, per unit of local contrast. None if there are too few strong edges to say."""
    L = L.astype(np.float32)
    grad = np.hypot(cv2.Sobel(L, cv2.CV_32F, 1, 0), cv2.Sobel(L, cv2.CV_32F, 0, 1)) / 8
    k = np.ones((7, 7), np.uint8)
    contrast = cv2.dilate(L, k) - cv2.erode(L, k)
    edges = contrast >= max(60.0, 0.6 * float(np.percentile(contrast, 99)))  # the hardest edges, so content that is merely soft can't count
    return float(np.percentile(grad[edges] / contrast[edges], 95)) if edges.sum() >= 200 else None


def edge_pattern():
    """Anti-aliased black shapes on white: one hard edge at every angle, drawn at 8x and reduced."""
    big = np.full((1024, 1024, 3), 255, np.uint8)
    rng = np.random.default_rng(K["SEED"])
    for _ in range(14):
        x, y, r = int(rng.integers(0, 1024)), int(rng.integers(0, 1024)), int(rng.integers(30, 120))
        cv2.circle(big, (x, y), r, (0, 0, 0), -1)
    return cv2.resize(big, (128, 128), interpolation=cv2.INTER_AREA)


def estimate_softness(ref, lossy):
    """Gaussian softness of the reference: the blur that makes hard synthetic edges, through the same compression, as steep as the reference's steepest edges."""
    target = sharp_stat(luma(ref))
    if target is None:
        return 0.0
    grid, pat = [0.0, 0.2, 0.35, 0.5, 0.7, 1.0], edge_pattern()
    stats = [sharp_stat(luma(capture(blur(pat, s) if s else pat, lossy))) for s in grid]
    falling = np.maximum.accumulate([-(x or 0.0) for x in stats])
    s = float(np.interp(-target, falling, grid))
    return min(round(s, 2), K["MAX_SOFT"]) if s >= 0.15 else 0.0


def noise_stat(L, mask):
    lap = cv2.Laplacian(L.astype(np.float32), cv2.CV_32F)[mask]
    keep = np.abs(lap) <= np.percentile(np.abs(lap), 99)
    return float(lap[keep].std()) if keep.any() else 0.0


def estimate_noise(ref, lossy):
    """Gaussian noise of the reference: the sigma that gives a flat patch of its paper tone, through the same compression, the same high-pass energy as its edge-free areas."""
    L = luma(ref).astype(np.float32)
    edges = cv2.Canny(np.clip(L, 0, 255).astype(np.uint8), 40, 80)
    flat = cv2.dilate(edges, np.ones((17, 17), np.uint8)) == 0  # 8 px clear of any edge: compression ringing stays inside its block
    if flat.sum() < 500:
        return 0.0
    # Noise covers the whole picture, so the cleanest flat tiles show it; texture and compression only add, so they're left out.
    tiles = [(noise_stat(L[y:y + 32, x:x + 32], flat[y:y + 32, x:x + 32]), float(np.median(L[y:y + 32, x:x + 32][flat[y:y + 32, x:x + 32]])))
             for y in range(0, L.shape[0] - 31, 32) for x in range(0, L.shape[1] - 31, 32) if flat[y:y + 32, x:x + 32].mean() >= 0.9]
    if len(tiles) < 4:
        return 0.0
    tiles.sort()
    clean = tiles[:max(1, len(tiles) // 10)]
    target, gray = float(np.median([t[0] for t in clean])), float(np.median([t[1] for t in clean]))
    grid, patch = [0.0, 0.4, 0.8, 1.2, 1.6, 2.0, 3.0, 4.0, 6.0, 8.0], np.full((128, 128, 3), gray, np.float64)
    whole = np.ones((128, 128), bool)
    stats = []
    for s in grid:
        n = clip8(patch + np.random.default_rng(K["SEED"]).normal(0, s, patch.shape)) if s else clip8(patch)
        stats.append(noise_stat(luma(capture(n, lossy)), whole))
    s = float(np.interp(target, np.maximum.accumulate(stats), grid))
    return min(round(s, 1), K["MAX_NOISE"]) if s >= 0.3 else 0.0


def print_model(base, ref, guess=False):
    """One line, usable as --capture. Softness and noise come from the reference alone, and go only into the candidate's capture chain."""
    soft, noise = estimate_softness(ref, base), estimate_noise(ref, base)
    print(",".join([base] + ["guess"] * guess + (["soft=%g" % soft] if soft else []) + (["noise=%g" % noise] if noise else [])))


def estimate_capture(a):
    """Works out how the reference was captured, from the source file's own facts and the reference's own pixels."""
    if a.image:
        im = Image.open(a.image)
        ref = load(a.image)
        colour_note(a.image)
        if im.format == "JPEG":
            std = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99]
            table = sorted(im.quantization.items())[0][1]
            s = 100.0 * sum(table) / sum(std)
            print_model("jpeg:%d" % min(100, max(1, round((200 - s) / 2 if s <= 100 else 5000 / s))), ref)
        elif im.format == "WEBP" and not webp_is_lossless(a.image):
            print_model("webp:75", ref, guess=True)  # a WebP file doesn't record its quality
        else:
            print_model("none", ref)
        return
    ref = load(a.ref)
    try:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time,size,flags", "-of", "csv=p=0", a.video], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        unmeasured("ffprobe couldn't read the video: %s" % e)
    size = None
    for line in o.splitlines():
        f = line.split(",")
        if len(f) >= 3 and "K" in f[2] and float(f[0]) <= a.time:
            size = int(f[1])
    if not size:
        unmeasured("no keyframe at or before %s s" % a.time)
    grid = list(range(6, 50, 2))
    sizes = [encode_h264(ref, q)[1] for q in grid]
    print_model("h264:%d" % grid[int(np.argmin([abs(np.log(s / size)) for s in sizes]))], ref)


def positives(ref):
    out = {"self": ref.copy(), "blur1.2": blur(ref, 1.2), "jpeg70": jpeg(ref, 70)}
    for dx, dy in SHIFTS:
        out["shift_%+d_%+d" % (dx, dy)] = shift(ref, dx, dy)
    # Resampling controls, from the package's threshold-coupling audit: capture and rendering never land on the same pixel grid.
    h, w = ref.shape[:2]
    out["halfpixel"] = cv2.warpAffine(ref, np.float32([[1, 0, 0.5], [0, 1, 0.5]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for f in (0.75, 0.5):
        small = cv2.resize(ref, (round(w * f), round(h * f)), interpolation=cv2.INTER_AREA)
        out["resample%g" % f] = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    return out


def biggest_lit(rm, L, pct=92):
    if not rm.any():
        return None
    cut = np.percentile(L[rm], pct)
    n, lab, st, _ = cv2.connectedComponentsWithStats(((L >= cut) & rm).astype(np.uint8), connectivity=8)
    limit = 0.15 * rm.sum()
    best, area = 0, 0
    for i in range(1, n):
        if area < st[i, cv2.CC_STAT_AREA] <= limit:
            best, area = i, st[i, cv2.CC_STAT_AREA]
    return (lab == best) if best else None


def bbox(mask):
    ys, xs = np.nonzero(mask)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def negatives(ref, regions):
    rng = np.random.default_rng(K["SEED"])
    L = luma(ref)
    h, w = L.shape
    named = {k: v for k, v in regions.items() if k != "all"} or {"all": regions["all"]}
    out = {"blur1.2": blur(ref, 1.2), "blur3": blur(ref, 3), "blur6": blur(ref, 6), "shift4": shift(ref, 4, 4), "shift8": shift(ref, 8, -8),
           "darken10": clip8(ref.astype(float) * 0.9), "brighten10": clip8(ref.astype(float) * 1.1)}
    low = cv2.GaussianBlur(ref.astype(np.float64), (0, 0), 24)
    out["value_mass_move"] = clip8(ref - low + np.roll(low, (30, 30), axis=(0, 1)))
    band = ref.astype(np.float64) - cv2.GaussianBlur(ref.astype(np.float64), (0, 0), 8)
    turned = cv2.resize(cv2.rotate(band, cv2.ROTATE_90_CLOCKWISE), (w, h), interpolation=cv2.INTER_LINEAR)
    out["region_style_swap"] = clip8(ref - band + turned)

    def per_region(fn):
        a = ref.copy()
        for name in sorted(named):
            a = fn(a, named[name])
        return a

    def colour(a, rm):
        a = a.astype(np.float64)
        a[rm] += (-10, 0, 25)
        return clip8(a)

    def missing(a, rm):
        m = biggest_lit(rm, L)
        if m is None:
            return a
        return cv2.inpaint(a, cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)), 5, cv2.INPAINT_TELEA)

    def extra(a, rm):
        ys, xs = np.nonzero(rm)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
        r = max(6, min(x1 - x0, y1 - y0) // 12)
        cx, cy = int(rng.integers(x0 + r, max(x0 + r + 1, x1 - r))), int(rng.integers(y0 + r, max(y0 + r + 1, y1 - r)))
        a = a.copy()
        col = tuple(int(v) for v in np.percentile(ref[rm], 99, axis=0))
        cv2.ellipse(a, (cx, cy), (r, r * 2 // 3), 20, 0, 360, col, -1)
        return a

    def swap(a, rm):
        x0, y0, x1, y1 = bbox(rm)
        s = max(12, min(x1 - x0, y1 - y0) // 2)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        a = a.copy()
        px0, py0 = cx - s // 2, cy - s // 2
        a[py0:py0 + s, px0:px0 + s] = a[py0:py0 + s, px0:px0 + s][::-1, ::-1]
        return a

    def outline(a, rm):
        m = biggest_lit(rm, L)
        if m is None:
            return a
        inner = cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
        a = a.copy()
        a[inner] = np.percentile(ref[rm], 20, axis=0)
        return a

    def blobs(a, rm):
        cut = np.percentile(L[rm], 92)
        lit = cv2.dilate(((L >= cut) & rm).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool) & rm
        grown = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        a = a.copy()
        a[lit] = grown[lit]
        return a

    def camo(a, rm):
        small = cv2.resize(a, (max(1, a.shape[1] // 12), max(1, a.shape[0] // 12)), interpolation=cv2.INTER_NEAREST)
        chips = cv2.resize(small, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST)
        a = a.copy()
        a[rm] = chips[rm]
        return a

    def pillars(a, rm):
        x0, y0, x1, y1 = bbox(rm)
        col = tuple(int(v) for v in np.percentile(ref[rm], 98, axis=0))
        a = a.copy()
        for frac in (0.3, 0.7):
            x = x0 + int((x1 - x0) * frac)
            cv2.rectangle(a, (x, y0 + (y1 - y0) // 5), (x + max(4, (x1 - x0) // 16), y1 - (y1 - y0) // 4), col, -1)
        return a

    def seams(a, rm):
        x0, y0, x1, y1 = bbox(rm)
        half = np.zeros(rm.shape, bool)
        half[y0:y1, x0:(x0 + x1) // 2] = True
        b = a.astype(np.float64)
        b[rm & half] += 18
        return clip8(b)

    def flat(a, rm):
        inner = cv2.erode(rm.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
        a = a.copy()
        if inner.any():
            a[inner] = ref[inner].mean(axis=0)
        return a

    def confetti(a, rm):
        ys, xs = np.nonzero(rm)
        col = tuple(int(v) for v in np.percentile(ref[rm], 99, axis=0))
        a = a.copy()
        for i in rng.integers(0, len(ys), 40):
            cv2.rectangle(a, (int(xs[i]), int(ys[i])), (int(xs[i]) + 2, int(ys[i]) + 2), col, -1)
        return a

    def dark_specks(a, rm):
        ys, xs = np.nonzero(rm)
        col = tuple(int(v) for v in np.percentile(ref[rm], 1, axis=0))
        a = a.copy()
        for i in rng.integers(0, len(ys), 40):
            cv2.rectangle(a, (int(xs[i]), int(ys[i])), (int(xs[i]) + 2, int(ys[i]) + 2), col, -1)
        return a

    for name, fn in [("colour_cast", colour), ("missing_element", missing), ("extra_element", extra), ("shape_swap", swap), ("mass_to_outline", outline),
                     ("lines_to_blobs", blobs), ("camo", camo), ("pillars", pillars), ("hard_seams", seams), ("flat_fill", flat), ("confetti", confetti), ("dark_specks", dark_specks)]:
        out[name] = per_region(fn)
    for m in EXTRAS:
        out.update(m.negatives(ref, regions))
    return out


# ---- measurement ---------------------------------------------------------------------------------------------------

class Meter:
    """Holds everything measured from the reference, so every cut and cutoff stays fixed for every candidate."""

    def __init__(self, ref, regions, clip_cuts=False, prep=None):
        """prep: a cache from prep_bytes() of a Meter built on this same reference, regions and tool (see meter_for)."""
        self.ref, self.regions = ref, regions
        self.h, self.w = ref.shape[:2]
        if prep is not None:
            self.__dict__.update(prep["meter"])
            self._rf = None
            self.extras = []
            for m, d in zip(EXTRAS, prep["extras"]):
                x = m.Rows.__new__(m.Rows)
                x.__dict__.update(d)
                x.ref, x.regions = ref, regions
                self.extras.append(x)
            self.fast, self.fast_extras = fast_backend(self)
            return
        self.L = luma(ref)
        grad = np.hypot(cv2.Sobel(self.L, cv2.CV_64F, 1, 0), cv2.Sobel(self.L, cv2.CV_64F, 0, 1))
        self.hi = float(max(np.percentile(grad, 90), 8.0))
        self.lo = self.hi / 2
        self.cuts = {}
        self.thin = set()  # rows whose reference set is empty, nearly so, or cut inside the region's own noise: they can be read, but they can never gate
        self.step = {}  # the smallest move a percentile row of each region can make: one step between the reference's own grey levels
        for n, m in regions.items():
            v = self.L[m]
            u = np.unique(np.round(v, 6))  # rounded, so one grey level's float noise isn't a step
            self.step[n] = float(np.diff(u).min()) if len(u) > 1 else 1.0
            med = float(np.percentile(v, 50))
            self.cuts[n] = {"lit": float(np.percentile(v, 90)), "dark": float(np.percentile(v, 10)), "mark": float(np.percentile(v, 97)),
                            "ink": min(max(float(np.percentile(v, 3)), med / 2), med - 20)}  # clearly darker than the region's own tone, never inside its noise
            if clip_cuts:  # under a capture model a cut sitting on clipped black or white is decided by compression noise
                self.cuts[n].update({"lit": min(self.cuts[n]["lit"], 235.0), "dark": max(self.cuts[n]["dark"], 20.0), "mark": min(self.cuts[n]["mark"], 240.0)})
            for side in ("lit", "dark"):  # the same 20 levels the ink cut keeps: closer to the region's own tone, the set is just its noise
                # A cut inside one flat fill (a tenth of the region within 2 levels of it) splits that fill by its noise alone.
                if abs(self.cuts[n][side] - med) < 20 or float((np.abs(v - self.cuts[n][side]) <= 2).mean()) > 0.10:
                    self.thin.update("shape.%s.%s_%s" % (n, side, x) for x in ("miss", "area", "parts"))
        self.q = {n: cv2.resize(m.astype(np.uint8), (self.w // 4, self.h // 4), interpolation=cv2.INTER_NEAREST).astype(bool) for n, m in regions.items()}
        self._rf = None  # the Python features of the reference; only the Python measure needs them
        self.extras = [m.Rows(self) for m in EXTRAS]
        self.fast, self.fast_extras = fast_backend(self)

    def prep_bytes(self):
        """Everything __init__ worked out from the reference, before any measure. The C++ backend is rebuilt on load, never cached."""
        skip = ("ref", "regions", "_rf", "extras", "fast", "fast_extras")
        return pickle.dumps({"meter": {k: v for k, v in self.__dict__.items() if k not in skip},
                             "extras": [{k: v for k, v in x.__dict__.items() if k not in ("ref", "regions")} for x in self.extras]}, protocol=5)

    @property
    def rf(self):
        if self._rf is None:
            self._rf = self.features(self.ref)
        return self._rf

    def edges(self, L):
        g = cv2.GaussianBlur(L, (0, 0), 1.0)
        gx, gy = np.int16(np.clip(cv2.Sobel(g, cv2.CV_64F, 1, 0), -32767, 32767)), np.int16(np.clip(cv2.Sobel(g, cv2.CV_64F, 0, 1), -32767, 32767))
        return cv2.Canny(gx, gy, self.lo, self.hi, L2gradient=True) > 0

    def features(self, a):
        L = luma(a)
        f = {"a": a, "L": L}
        prev, f["bands"] = L, {}
        for s in K["BANDS"]:
            g = cv2.GaussianBlur(L, (0, 0), s)
            f["bands"][s] = prev - g
            prev = g
        f["l8"] = cv2.resize(L, (max(1, self.w // 8), max(1, self.h // 8)), interpolation=cv2.INTER_AREA)
        f["l16"] = cv2.resize(L, (max(1, self.w // 16), max(1, self.h // 16)), interpolation=cv2.INTER_AREA)
        f["lq"] = cv2.resize(L, (self.w // 4, self.h // 4), interpolation=cv2.INTER_AREA)
        e = self.edges(L)
        f["e"] = e
        f["dt"] = cv2.distanceTransform((~e).astype(np.uint8), cv2.DIST_L2, 3) if e.any() else np.full(L.shape, 999.0, np.float32)
        gx, gy = cv2.Sobel(L, cv2.CV_64F, 1, 0), cv2.Sobel(L, cv2.CV_64F, 0, 1)
        j11, j22, j12 = (cv2.GaussianBlur(x, (0, 0), 2.0) for x in (gx * gx, gy * gy, gx * gy))
        f["angle"] = (0.5 * np.arctan2(2 * j12, j11 - j22)) % np.pi
        f["energy"] = np.sqrt((j11 - j22) ** 2 + 4 * j12 ** 2)
        return f

    @staticmethod
    def parts(mask):
        n, _, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
        return int((st[1:, cv2.CC_STAT_AREA] >= 4).sum()) if n > 1 else 0

    @staticmethod
    def worst_tile(err, mask, size):
        m = mask.astype(np.float64)
        num = cv2.blur(err * m, (size, size), borderType=cv2.BORDER_CONSTANT)
        den = cv2.blur(m, (size, size), borderType=cv2.BORDER_CONSTANT)
        ok = den >= 0.5
        return float((num[ok] / den[ok]).max()) if ok.any() else 0.0

    @staticmethod
    def small_marks(mask):
        n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
        keep = np.zeros(n, bool)
        keep[1:] = st[1:, cv2.CC_STAT_AREA] <= 64
        return keep[lab], int(keep.sum())

    def measure(self, a):
        """Returns {row: (value, reference value, floor key)}. A row's deviation is |value - reference value|.
        Uses the C++ build in cpp\\ when it is there (bit-identical, see cpp\\test_*_equal.py); otherwise this file's Python."""
        if self.fast is None:
            return self.measure_py(a)
        out = self.fast.measure(a)
        for x in self.fast_extras:
            out.update(x.measure(a))
        return out

    def measure_py(self, a):
        f = self.features(a)
        rf = self.rf
        out = {}
        segs = cv2.HoughLinesP((f["e"] * 255).astype(np.uint8), 1, np.pi / 180, 30, minLineLength=30, maxLineGap=2)
        stray = []
        if segs is not None:
            for x0, y0, x1, y1 in segs.reshape(-1, 4).tolist():  # OpenCV 4 returns (N,1,4), OpenCV 5 returns (N,4)
                ts = np.linspace(0, 1, 7)
                xs, ys = np.rint(x0 + (x1 - x0) * ts).astype(int), np.rint(y0 + (y1 - y0) * ts).astype(int)
                if (rf["dt"][ys, xs] > 3).all():
                    stray.append(((x0 + x1) // 2, (y0 + y1) // 2, float(np.hypot(x1 - x0, y1 - y0))))
        for n, m in self.regions.items():
            mq, c = self.q[n], self.cuts[n]
            v, rv = f["L"][m], rf["L"][m]
            for p in K["PCTS"]:
                out["light.%s.p%d" % (n, p)] = (float(np.percentile(v, p)), float(np.percentile(rv, p)), "light.p")
            for i, ch in enumerate("rgb"):
                out["light.%s.mean_%s" % (n, ch)] = (float(a[m][:, i].mean()), float(self.ref[m][:, i].mean()), "light.mean")
            rb, rrb = a[m][:, 0].astype(float) - a[m][:, 2], self.ref[m][:, 0].astype(float) - self.ref[m][:, 2]
            out["light.%s.warm_share" % n] = (float((rb > 20).mean()), float((rrb > 20).mean()), "light.share")
            out["light.%s.cool_share" % n] = (float((rb < -20).mean()), float((rrb < -20).mean()), "light.share")
            for s in K["BANDS"]:
                base = float(rf["bands"][s][m].std())
                out["detail.%s.b%g" % (n, s)] = (float(f["bands"][s][m].std()) / base if base > 1e-9 else 1.0, 1.0, "detail")
            ha = np.bincount((a[m] // 32).astype(np.int64) @ np.array([64, 8, 1]), minlength=512) / m.sum()
            hb = np.bincount((self.ref[m] // 32).astype(np.int64) @ np.array([64, 8, 1]), minlength=512) / m.sum()
            out["palette.%s.miss" % n] = (float(1 - np.minimum(ha, hb).sum()), 0.0, "palette")
            for key, cap in (("l8", 8), ("l16", 16)):
                mm = cv2.resize(m.astype(np.uint8), (f[key].shape[1], f[key].shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool)
                out["mass.%s.rmse%d" % (n, cap)] = (float(np.sqrt(((f[key][mm] - rf[key][mm]) ** 2).mean())) if mm.any() else 0.0, 0.0, "mass")
            for side, cut, sign in (("lit", c["lit"], 1), ("dark", c["dark"], -1)):
                ma, mb = (sign * f["lq"] >= sign * cut) & mq, (sign * rf["lq"] >= sign * cut) & mq
                u = (ma | mb).sum()
                if int(mb.sum()) < max(K["MIN_SET_PX"], K["MIN_SET_SHARE"] * int(mq.sum())):
                    self.thin.update("shape.%s.%s_%s" % (n, side, x) for x in ("miss", "area", "parts"))
                out["shape.%s.%s_miss" % (n, side)] = (float(1 - (ma & mb).sum() / u) if u else 0.0, 0.0, "shape.iou")
                base = max(1, int(mb.sum()))
                out["shape.%s.%s_area" % (n, side)] = (float(ma.sum()) / base, 1.0, "shape.area")
                ref_parts = max(1, self.parts(mb))  # a tolerance can't be finer than one whole part
                out["shape.%s.%s_parts" % (n, side)] = (float(self.parts(ma)) / ref_parts, 1.0, "shape.parts", 1.01 / ref_parts)
            er, ea = rf["e"] & m, f["e"] & m
            dm = np.minimum(f["dt"][er], 16) if er.any() else np.zeros(1)
            dx = np.minimum(rf["dt"][ea], 16) if ea.any() else np.zeros(1)
            out["edge.%s.missing" % n] = (float(dm.mean()), 0.0, "edge")
            out["edge.%s.extra" % n] = (float(dx.mean()), 0.0, "edge")
            out["edge.%s.missing_far" % n] = (float((dm > 4).mean()), 0.0, "edge")
            out["edge.%s.extra_far" % n] = (float((dx > 4).mean()), 0.0, "edge")
            def hist(ff):
                bins = np.minimum((ff["angle"][m] / np.pi * 12).astype(int), 11)
                h = np.bincount(bins, weights=ff["energy"][m], minlength=12)
                return h / max(h.sum(), 1e-9)
            out["flow.%s.dist" % n] = (float(np.abs(hist(f) - hist(rf)).sum()), 0.0, "flow")
            err_l, err_c = np.abs(f["L"] - rf["L"]), np.abs(a.astype(np.float64) - self.ref).mean(axis=2)
            for size in K["TILES"]:
                out["local.%s.value_tile%d" % (n, size)] = (self.worst_tile(err_l, m, size), 0.0, "local")
                out["local.%s.colour_tile%d" % (n, size)] = (self.worst_tile(err_c, m, size), 0.0, "local")
            out["exact.%s.mae" % n] = (float(err_c[m].mean()), 0.0, "exact")
            out["exact.%s.p99" % n] = (float(np.percentile(err_c[m], 99)), 0.0, "exact")
            sa, ca = self.small_marks((f["L"] >= c["mark"]) & m)
            sb, cb = self.small_marks((rf["L"] >= c["mark"]) & m)
            near_b = cv2.dilate((rf["L"] >= c["mark"]).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
            near_a = cv2.dilate((f["L"] >= c["mark"]).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
            if cb < K["MIN_MARKS"]:
                self.thin.add("marks.%s.count" % n)
            out["marks.%s.count" % n] = (float(ca) / max(1, cb), 1.0, "marks", 1.01 / max(1, cb))
            out["marks.%s.extra" % n] = (float((sa & ~near_b).sum()) / m.sum() * 1000, 0.0, "marks")
            out["marks.%s.missing" % n] = (float((sb & ~near_a).sum()) / m.sum() * 1000, 0.0, "marks")
            # Dark marks. Two pixels of slack, the most a positive moves anything. Pixels, not an area share, so one 3 px speck counts in a big region.
            ink_a, ink_b = f["L"] <= c["ink"], rf["L"] <= c["ink"]
            five = np.ones((5, 5), np.uint8)
            small_b, count_b = self.small_marks(ink_b & m)
            if count_b < K["MIN_MARKS"]:
                self.thin.add("marks.%s.dark_missing" % n)
            out["marks.%s.dark_extra" % n] = (float((ink_a & m & ~cv2.dilate(ink_b.astype(np.uint8), five).astype(bool)).sum()), 0.0, "marks")
            out["marks.%s.dark_missing" % n] = (float((small_b & ~cv2.dilate(ink_a.astype(np.uint8), five).astype(bool)).sum()), 0.0, "marks")
            # How much darker than the darkest reference pixel within 2 px: a speck the capture greyed above the ink cut still shows here.
            out["marks.%s.dark_peak" % n] = (max(0.0, float((cv2.erode(rf["L"], five).astype(np.float64) - f["L"])[m].max())), 0.0, "marks")  # only darker counts
            length = sum(s[2] for s in stray if m[min(s[1], self.h - 1), min(s[0], self.w - 1)])
            out["seam.%s.stray_length" % n] = (float(length / np.sqrt(m.sum())), 0.0, "seam")
        for x in self.extras:
            out.update(x.measure(a))
        return out


PREP_CACHE = "prep_cache.pkl"


def prep_key(g, clip_cuts):
    """What the reference prep depends on. Any change means the cache is stale and is rebuilt."""
    return hashlib.sha256(json.dumps([g["digest"], g["tool_sha256"], g["ref_sha256"], g["regions_source"], g["regions_spec"], g["size"], g.get("extras"), clip_cuts, np.__version__, cv2.__version__],
                                     sort_keys=True).encode()).hexdigest()


class PrepLoad(pickle.Unpickler):
    """Loads only numpy arrays and plain values, so a planted cache file can't run code."""
    SAFE = {("numpy._core.multiarray", "_reconstruct"), ("numpy._core.multiarray", "scalar"), ("numpy._core.numeric", "_frombuffer"),
            ("numpy", "ndarray"), ("numpy", "dtype"), ("builtins", "set"), ("builtins", "frozenset")}

    def find_class(self, module, name):
        if (module, name) in self.SAFE or (module == "numpy.dtypes" and name.endswith("DType")):
            return super().find_class(module, name)
        raise pickle.UnpicklingError("the prep cache may hold only numpy arrays and plain values, not %s.%s" % (module, name))


def save_prep(gate_dir, key, data):
    """The file is the key, a newline, then the pickled prep."""
    p = os.path.join(gate_dir, PREP_CACHE)
    tmp = p + ".%d.%d.tmp" % (os.getpid(), threading.get_ident())
    try:
        with open(tmp, "wb") as f:
            f.write(key.encode() + b"\n")
            f.write(data)
        os.replace(tmp, p)
    except OSError:  # another check is writing the same cache; this one only loses the speed-up
        with contextlib.suppress(OSError):
            os.remove(tmp)


def meter_for(g, gate_dir, ref, regions):
    """The Meter for a check. The reference prep comes from the cache beside gate.json when its key matches; a stale or missing cache is rebuilt."""
    clip = lossy_of(g.get("capture", "none")) != "none"
    key = prep_key(g, clip)
    try:
        with open(os.path.join(gate_dir, PREP_CACHE), "rb") as f:
            doc = PrepLoad(f).load() if f.readline() == key.encode() + b"\n" else None
        if isinstance(doc, dict) and isinstance(doc.get("meter"), dict) and len(doc["extras"]) == len(EXTRAS):
            return Meter(ref, regions, clip, prep=doc)
    except (OSError, EOFError, pickle.UnpicklingError, ValueError, KeyError, TypeError, AttributeError):
        pass
    m = Meter(ref, regions, clip)
    save_prep(gate_dir, key, m.prep_bytes())
    return m


def family(row):
    return row.split(".", 1)[0]


def floor_of(key):
    return K["FLOOR"][key]


def dev(triple):
    return abs(triple[0] - triple[1])


# ---- qualify -------------------------------------------------------------------------------------------------------

def submit_all(ex, meter, jobs):
    """jobs: [(name, fn)], fn() gives the image to measure. Measures them on every CPU thread; the caller reads them back in the jobs' order, so the gate is the same as one at a time."""
    return [(n, ex.submit(lambda f=f: meter.measure(f()))) for n, f in jobs]


def qualify(a):
    idle()
    a.rows = [os.path.abspath(p) for p in a.rows or []]
    load_extras(a.rows)
    ref = load(a.ref)
    h, w = ref.shape[:2]
    if h < 64 or w < 64:
        unmeasured("the reference is too small to qualify (%dx%d)" % (w, h))
    if not valid_capture(a.capture):
        unmeasured("--capture must be none, h264:QP (0-51), jpeg:Q or webp:Q (1-100), got %r" % a.capture)
    spec, reg_hash = default_regions(h, w), "default 3x3 grid"
    if a.regions:
        spec = json.load(open(a.regions, encoding="utf-8-sig"))
        base = os.path.dirname(os.path.abspath(a.regions))
        for item in spec:  # absolute, so check finds the masks from any folder; their contents go in the hash, so an edited mask means a new gate
            if "mask" in item and not os.path.isabs(item["mask"]):
                item["mask"] = os.path.join(base, item["mask"])
        reg_hash = hashlib.sha256((sha(a.regions) + "".join(sha(i["mask"]) for i in spec if "mask" in i and os.path.isfile(i["mask"]))).encode()).hexdigest()
    regions = build_regions(spec, h, w, os.path.dirname(os.path.abspath(a.regions)) if a.regions else ".")
    held = None
    if a.heldout:
        held = load(a.heldout)
        if held.shape != ref.shape:
            unmeasured("the held-out frame is %s, the reference is %s; register it first, never resize silently" % (held.shape, ref.shape))
    colour_note(a.ref)
    if reuse_gate(a, spec, reg_hash):
        return
    lossy = lossy_of(a.capture)  # softness and noise belong to the candidate's chain, never to a tolerance
    meter = Meter(ref, regions, clip_cuts=lossy != "none")
    prep = meter.prep_bytes()  # before any measure; saved beside gate.json once the digest is known
    jobs = [(k, lambda v=v: capture(v, lossy)) for k, v in positives(ref).items()]
    jobs += [("capture_" + model, lambda model=model: capture(ref, model)) for model in nearby_captures(lossy)]
    if lossy != "none":  # the encoder reacts to tiny input differences, so seeded dithers measure its noise
        jobs += [("capture_dither%d" % seed, lambda seed=seed: capture(clip8(ref.astype(np.float64) + np.random.default_rng(seed).integers(-3, 4, ref.shape)), lossy)) for seed in (1, 2, 3, 4)]
    ex = ThreadPoolExecutor(os.cpu_count() or 1)
    pos_f = submit_all(ex, meter, jobs)
    # The negatives are made here while the positives are measured; their measuring doesn't need the tolerances, only the verdicts below do.
    jobs = [("neg_" + k, lambda v=v: capture(v, lossy)) for k, v in negatives(ref, regions).items()]
    if held is not None:
        jobs.append(("heldout", lambda: held))
    # Softness and noise are estimates. A row that a 50% error in either would push past its tolerance can't be honest, so it can't gate.
    _, soft, nz = capture_parts(a.capture)
    alts = [",".join([lossy] + (["soft=%g" % s2] if s2 else []) + (["noise=%g" % n2] if n2 else [])) for s2, n2 in {(soft * 0.5, nz), (soft * 1.5, nz), (soft, nz * 0.5), (soft, nz * 1.5)}] if soft or nz else []
    if alts:
        jobs += [("here", lambda: capture(ref, a.capture))] + [("alt%d" % i, lambda m=m: capture(ref, m)) for i, m in enumerate(alts)]
    got_f = submit_all(ex, meter, jobs)
    pos = {n: f.result() for n, f in pos_f}
    got = {n: f.result() for n, f in got_f}
    ex.shutdown()
    tol = {}
    rows = sorted(pos["self"])
    for r in rows:
        keys = [k for k in pos if not skipped(family(r), k)]
        worst = max(dev(pos[k][r]) for k in keys)
        tri = pos["self"][r]
        tol[r] = max(K["TOL_FACTOR"] * worst, floor_of(tri[2]), tri[3] if len(tri) > 3 else 0.0) + 1e-9
    neg ={k[4:]: v for k, v in got.items() if k.startswith("neg_")}
    held_rows = got.get("heldout")
    sens = set()
    for i in range(len(alts)):
        sens.update(r for r in rows if abs(got["alt%d" % i][r][0] - got["here"][r][0]) > tol[r])
    table = {}
    for r in rows:
        fam = family(r)
        fail_pos = [k for k in pos if dev(pos[k][r]) > tol[r] and not skipped(fam, k)]
        if held_rows is not None and dev(held_rows[r]) > tol[r]:
            fail_pos.append("heldout")
        if r in meter.thin:
            fail_pos.append("thin_reference_set")
        if fam == "light" and re.fullmatch(r"p\d+", r.split(".")[-1]) and tol[r] < meter.step[r.split(".")[1]]:
            fail_pos.append("finer_than_one_step")  # the positives never moved it, and one grey level of noise would fail it
        if r in sens:
            fail_pos.append("capture_estimate_sensitive")
        caught = [k for k in MATCHING_NEGATIVES[fam] if dev(neg[k][r]) > tol[r]]
        table[r] = {"tol": round(tol[r], 6), "ref": round(pos["self"][r][1], 6), "failing_positives": fail_pos, "caught_by": caught, "gate": not fail_pos and bool(caught)}
    gate_rows = [r for r in rows if table[r]["gate"]]
    blind = [k for k in neg if not any(dev(neg[k][r]) > tol[r] for r in gate_rows)]
    os.makedirs(a.out, exist_ok=True)
    tool_sha = tool_hash(a.rows)
    doc = {"tool_sha256": tool_sha, "ref": os.path.abspath(a.ref), "ref_sha256": sha(a.ref), "regions_source": reg_hash, "regions_spec": spec,
           "heldout": os.path.abspath(a.heldout) if a.heldout else None, "heldout_sha256": sha(a.heldout) if a.heldout else None,
           "constants": K, "extras": a.rows, "capture": a.capture, "size": [w, h], "rows": table, "gate_rows": gate_rows, "blind_spots": blind,
           "negatives_tested": sorted(neg), "positives_tested": sorted(pos) + (["heldout"] if held is not None else [])}
    doc["digest"] = hashlib.sha256(json.dumps({"t": table, "r": doc["ref_sha256"], "tool": tool_sha, "capture": a.capture}, sort_keys=True).encode()).hexdigest()
    json.dump(doc, open(os.path.join(a.out, "gate.json"), "w", encoding="utf-8"), indent=1)
    save_prep(a.out, prep_key(doc, lossy != "none"), prep)
    if not gate_rows:
        unmeasured("no row qualified, so this reference has no usable gate")
    summary(doc)


def summary(doc):
    rows, gate_rows, neg, blind = doc["rows"], doc["gate_rows"], doc["negatives_tested"], doc["blind_spots"]
    print(json.dumps({"rows": len(rows), "gate_rows": len(gate_rows), "diagnostic_rows": len(rows) - len(gate_rows), "negatives_caught": "%d/%d" % (len(neg) - len(blind), len(neg)),
                      "blind_spots": blind, "heldout": bool(doc["heldout"]), "capture": doc["capture"], "digest": doc["digest"]}))
    if not doc["heldout"]:
        print("WARNING: no held-out frame, so these rows meet only 4 of the 5 required positives. Give a registered second frame if one exists.")


def reuse_gate(a, spec, reg_hash):
    """True if --out already holds a gate qualified from these exact inputs (reference, held-out, regions, capture, row files) by this exact tool.
    Qualifying is deterministic, so it would write the same table; a gate with any difference, or no gate rows, is qualified again."""
    p = os.path.join(a.out, "gate.json")
    try:
        g = json.load(open(p, encoding="utf-8"))
        same = (g["ref"], g["ref_sha256"], g["heldout"], g["heldout_sha256"], g["regions_source"], g["regions_spec"], g["capture"], g["extras"], g["tool_sha256"], g["constants"]) == \
               (os.path.abspath(a.ref), sha(a.ref), os.path.abspath(a.heldout) if a.heldout else None, sha(a.heldout) if a.heldout else None, reg_hash, spec, a.capture, a.rows,
                tool_hash(a.rows), json.loads(json.dumps(K)))
        same = same and bool(g["gate_rows"]) and g["digest"] == hashlib.sha256(json.dumps({"t": g["rows"], "r": g["ref_sha256"], "tool": g["tool_sha256"], "capture": g["capture"]}, sort_keys=True).encode()).hexdigest()
    except (OSError, ValueError, KeyError, TypeError):
        return False
    if same:
        summary(g)
        print("REUSED the gate already in %s: same inputs and tool, so qualifying again would write the same table" % a.out)
    return same


def read_gate(gate_dir):
    p = os.path.join(gate_dir, "gate.json")
    if not os.path.isfile(p):
        unmeasured("no gate.json in " + gate_dir)
    g = json.load(open(p, encoding="utf-8"))
    for p in g.get("extras", []):
        if not os.path.isfile(p):
            unmeasured("row family file missing: " + p)
    if g["tool_sha256"] != tool_hash(g.get("extras")):
        unmeasured("replicate_gate.py changed after this gate was qualified; run qualify again")
    if not os.path.isfile(g["ref"]) or g["ref_sha256"] != sha(g["ref"]):
        unmeasured("the reference changed or moved after this gate was qualified")
    load_extras(g.get("extras"))
    if g["heldout"] and (not os.path.isfile(g["heldout"]) or g["heldout_sha256"] != sha(g["heldout"])):
        unmeasured("the held-out frame changed or moved after this gate was qualified")
    return g


def regions_of(g):
    return build_regions(g["regions_spec"], g["size"][1], g["size"][0], ".")


def load_cand(path, g):
    c = load(path)
    if c.shape[:2] != (g["size"][1], g["size"][0]):
        unmeasured("the candidate is %dx%d, the reference is %dx%d; capture at the reference size, never resize to make it fit" % (c.shape[1], c.shape[0], g["size"][0], g["size"][1]))
    return c


# ---- check ---------------------------------------------------------------------------------------------------------

def font(size):
    for p in (r"C:\Windows\Fonts\arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


BG, RED, GREEN, GOLD, WHITE, GREY = (15, 19, 26), (240, 96, 96), (130, 216, 140), (246, 196, 92), (235, 238, 245), (170, 174, 182)


def worst_box(ref, cand):
    err = np.abs(ref.astype(np.float64) - cand).mean(axis=2)
    h, w = err.shape
    s = min(max(64, min(h, w) // 5), h, w)  # ours: a 64 px tall reference left an empty window (argmax error)
    blurred = cv2.blur(err, (s, s), borderType=cv2.BORDER_CONSTANT)
    half = s // 2
    window = blurred[half:max(half + 1, h - s + half + 1), half:max(half + 1, w - s + half + 1)]
    y, x = np.unravel_index(np.argmax(window), window.shape)
    return int(x), int(y), int(x) + s, int(y) + s


def panel(a, width):
    im = Image.fromarray(a)
    return im.resize((width, round(a.shape[0] * width / a.shape[1])), Image.LANCZOS)


def wrap(text, limit=150):
    return text if len(text) <= limit else text[:limit - 3] + "..."


def write_board(path, title, ref, images, box, lines, marks=()):
    """marks: [(region box, colour)] drawn on the last (newest) panel, where the worst failing rows sit."""
    n = 1 + len(images)
    pw = (1600 - 12 * (n + 1)) // n
    panels = [("REF", GREY, ref)] + images
    top = [panel(p[2], pw) for p in panels]
    x0, y0, x1, y1 = box
    zooms = [panel(p[2][y0:y1, x0:x1], pw) for p in panels]
    pad, th = 12, 56
    height = th + top[0].height + 34 + zooms[0].height + 18 + 34 * len(lines) + 16
    board = Image.new("RGB", (1600, height), BG)
    d = ImageDraw.Draw(board)
    d.text((pad, 14), wrap(title, 110), font=font(26), fill=WHITE)
    scale = pw / ref.shape[1]
    for i, (name, col, _) in enumerate(panels):
        x = pad + i * (pw + pad)
        board.paste(top[i], (x, th))
        if i == len(panels) - 1:
            for (bx0, by0, bx1, by1), mc in marks:
                d.rectangle([x + bx0 * scale, th + by0 * scale, x + bx1 * scale, th + by1 * scale], outline=mc, width=3)
        d.rectangle([x + x0 * scale, th + y0 * scale, x + x1 * scale, th + y1 * scale], outline=GOLD, width=2)
        d.text((x + 4, th + top[i].height + 6), name, font=font(19), fill=col)
        board.paste(zooms[i], (x, th + top[i].height + 34))
    y = th + top[0].height + 34 + zooms[0].height + 18
    for text, col, size in lines:
        d.text((pad, y), wrap(text, 135), font=font(size), fill=col)
        y += 34
    board.save(path, compress_level=1)  # boards are for eyes; fast compression saves seconds per batch


def history_path(gate_dir):
    return os.path.join(gate_dir, "history.jsonl")


def read_history(gate_dir):
    p = history_path(gate_dir)
    if not os.path.isfile(p):
        return []
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def used_label(gate_dir, labels):
    """Refuses a label this gate already checked: the history follows bases by label, so a reused one breaks every lineage after it."""
    seen = {h["label"] for h in read_history(gate_dir)}
    dup = [l for l in labels if l in seen]
    if dup:
        unmeasured("label %s was already checked against this gate; use a new label" % ", ".join(dup))


def lineage(hist, base):
    """The two checks this candidate descends from, newest first, following each check's base. Checks with no base form one line of their own."""
    if base is None:
        return [h for h in hist if h.get("base") is None][-2:][::-1]
    out, end = [], len(hist)
    while base is not None and len(out) < 2:
        i = next((j for j in range(end - 1, -1, -1) if hist[j]["label"] == base), None)
        if i is None:
            break
        out.append(hist[i])
        end, base = i, hist[i].get("base")
    return out


def stuck_rows(hist, fails, base=None, ratios=None):
    """Rows that failed here and in the two checks before it in this lineage, with no documented method change for that row in those
    checks, and whose ratio did not improve by at least 10% across the three. An unknown ratio counts as no improvement."""
    line = lineage(hist, base)
    if len(line) < 2:
        return []
    ratios = ratios or {}
    out = []
    for r in fails:
        if not all(r in h["fails"] and r not in h.get("method_rows", []) for h in line):
            continue
        old, cur = line[-1].get("ratios", {}).get(r), ratios.get(r)
        if old is None or cur is None or cur > old * 0.9 + 1e-9:
            out.append(r)
    return out


def due_rows(hist, fails, base, method_rows):
    """Rows that failed here and in the base check with no method change for them: their next failing check is the 3rd,
    so the method change has to be named on that next check, before its result is known."""
    line = lineage(hist, base)[:1]
    if not line:
        return []
    return [r for r in fails if r in line[0]["fails"] and r not in line[0].get("method_rows", []) and r not in method_rows]


NOISE_REACH = 36  # 3 x the largest band sigma (12): how far a real change can move a measurement


def noise_reach(diff, regions, model):
    """Pixels of each region within NOISE_REACH of a change. None without a capture model, where measurements are exact."""
    if lossy_of(model) == "none":  # a softness or noise step is local, so the measurements stay exact
        return None
    near = cv2.dilate(diff.astype(np.uint8), np.ones((2 * NOISE_REACH + 1, 2 * NOISE_REACH + 1), np.uint8)).astype(bool)
    return {n: int((near & m).sum()) for n, m in regions.items() if n != "all"}


def split_noise(new, by_region):
    """Under a capture model, a new fail in a region out of reach of every changed pixel is encoder noise."""
    real = [r for r in new if by_region.get(r.split(".")[1], 1) > 0]
    return real, [r for r in new if r not in real]


ADVICE = {"light": ("bright", "dark"), "shape": ("large", "small"), "ink": ("thick", "thin"), "tone": ("coarse", "fine")}


def advice(rows, fails):
    """Direction and size of the change for number-only misses (light levels, shape areas, ink widths, tone pitch). Advice only, never a verdict."""
    out = []
    for r in fails:
        fam, reg, stat = (r.split(".", 2) + ["", ""])[:3]
        ok = (fam == "light" and re.fullmatch(r"p\d+|mean_[rgb]", stat)) or (fam == "shape" and stat.endswith("_area")) or \
             (fam == "ink" and re.fullmatch(r"p\d+|ratio", stat)) or (fam == "tone" and stat == "pitch")
        v, ref = rows[r]["value"], rows[r]["ref"]
        if not ok or abs(ref) < 1e-9 or v == ref:
            continue
        pct = (v - ref) / abs(ref) * 100
        out.append({"row": r, "region": reg, "change_pct": round(-pct, 1), "text": "%s %s %.0f%% too %s" % (reg, stat, abs(pct), ADVICE[fam][pct < 0])})
    return out


def fix_first(rows, fails):
    """Failing gate rows grouped by region, the region with the largest summed ratio first."""
    groups = {}
    for r in fails:
        groups.setdefault((r.split(".") + [r])[1], []).append(r)
    return sorted(({"region": n, "ratio_sum": round(sum(rows[r]["ratio"] for r in rs), 3), "rows": rs} for n, rs in groups.items()), key=lambda d: -d["ratio_sum"])


def heat(ratio):
    """Gold at ratio 1, red from ratio 4 up."""
    t = min(1.0, max(0.0, (ratio - 1) / 3))
    return tuple(int(round(g + (r - g) * t)) for g, r in zip(GOLD, RED))


def check(a, meter=None, res=None, ctx=None):
    """meter, res and ctx (gate, reference, regions, already read and verified) let a batch share one Meter and measure in parallel;
    the result is the same as a lone check."""
    t0 = datetime.datetime.now()
    idle()
    if ctx is None:
        g = read_gate(a.gate)
        ref, regions = load(g["ref"]), regions_of(g)
    else:
        g, ref, regions = ctx
    cand = load_cand(a.cand, g)
    if res is None:
        meter = meter or meter_for(g, a.gate, ref, regions)
        res = meter.measure(capture(cand, g.get("capture", "none")))
    rows = {}
    for r, tri in res.items():
        t = g["rows"][r]["tol"]
        rows[r] = {"value": round(tri[0], 4), "ref": round(tri[1], 4), "tol": t, "ratio": round(dev(tri) / t, 3), "result": "FAIL" if dev(tri) > t else "PASS", "gate": g["rows"][r]["gate"]}
    fails = sorted([r for r in g["gate_rows"] if rows[r]["result"] == "FAIL"], key=lambda r: -rows[r]["ratio"])
    diag = sorted([r for r, x in rows.items() if not x["gate"] and x["result"] == "FAIL"], key=lambda r: -rows[r]["ratio"])
    score = float(np.mean([max(0.0, 1 - rows[r]["ratio"] / 8) for r in g["gate_rows"]]))
    os.makedirs(a.out, exist_ok=True)
    doc = {"label": a.label, "cand": os.path.abspath(a.cand), "cand_sha256": sha(a.cand), "gate_digest": g["digest"], "time": datetime.datetime.now().isoformat(timespec="seconds"),
           "gate_rows": len(g["gate_rows"]), "failing": len(fails), "fails": fails, "diagnostic_failing": diag, "score_reported_only": round(score, 4),
           "heldout_used": bool(g["heldout"]), "blind_spots": g["blind_spots"], "rows": rows,
           "fix_first": fix_first(rows, fails), "adjust_reported_only": advice(rows, fails)}
    base_img, new, gained, keep = None, [], [], True
    changed = None
    if a.base:
        b = json.load(open(a.base, encoding="utf-8"))
        if b["gate_digest"] != g["digest"]:
            unmeasured("the base was measured with a different gate")
        base_img = load_cand(b["cand"], g)
        if sha(b["cand"]) != b["cand_sha256"]:
            unmeasured("the base image changed after it was measured")
        new = sorted([r for r in g["gate_rows"] if rows[r]["result"] == "FAIL" and b["rows"][r]["result"] == "PASS"], key=lambda r: -rows[r]["ratio"])
        diff = (base_img != cand).any(axis=2)
        by_region = {n: int((diff & m).sum()) for n, m in regions.items() if n != "all"}
        reach = noise_reach(diff, regions, g.get("capture", "none"))
        if reach is not None:
            new, doc["noise_ignored"] = split_noise(new, reach)
        gained = sorted(r for r in g["gate_rows"] if rows[r]["result"] == "PASS" and b["rows"][r]["result"] == "FAIL")
        keep = not new
        changed = {"total_px": int(diff.sum()), "by_region": by_region}
        doc.update({"base": b["label"], "newly_failing": new, "newly_passing": gained, "keep": keep, "changed_px": changed, "base_score_reported_only": b["score_reported_only"]})
        if not keep:  # a guide for undoing only the part that broke something; the next check still decides
            bad = {}
            for r in new:
                bad[r.split(".")[1]] = bad.get(r.split(".")[1], 0) + 1
            doc["revert_regions"] = bad
            doc["clean_changed_regions"] = sorted(n for n, px in by_region.items() if px and n not in bad)
    hist = read_history(a.gate)
    method_rows = [x for x in (a.method_rows or "").split(",") if x]
    stuck = stuck_rows(hist, fails, doc.get("base"), {r: rows[r]["ratio"] for r in fails})
    stuck = [r for r in stuck if r not in method_rows]
    doc["method_change_required"] = stuck
    doc["method_change_due"] = [r for r in due_rows(hist, fails, doc.get("base"), method_rows) if r not in stuck]
    doc["verdict"] = "GATE PASS" if not fails else "GATE FAIL"
    with open(history_path(a.gate), "a", encoding="utf-8") as f:
        f.write(json.dumps({"label": a.label, "base": doc.get("base"), "decision": "KEPT" if keep else "REJECTED", "fails": fails, "method_change": a.method_change, "method_rows": method_rows, "ratios": {r: rows[r]["ratio"] for r in fails}}) + "\n")
    lines = []
    if fails:
        lines.append(("FAILING FIRST: %d of %d gate rows fail. Worst: %s" % (len(fails), len(g["gate_rows"]), ", ".join("%s %.4g vs %.4g" % (r, rows[r]["value"], rows[r]["ref"]) for r in fails[:3])), RED, 22))
    else:
        lines.append(("All %d gate rows pass, 0 fail" % len(g["gate_rows"]), GREEN, 22))
    if new:
        lines.append(("NEW FAILS: %d. %s. NOT KEPT" % (len(new), ", ".join(new[:4])), RED, 22))
    elif a.base:
        lines.append(("HELD: 0 new fails vs %s; %d rows newly pass. KEPT" % (doc["base"], len(gained)), GREEN, 22))
    if changed:
        lines.append(("Changed vs base: %d px. By region: %s" % (changed["total_px"], ", ".join("%s %d" % kv for kv in changed["by_region"].items() if kv[1])), GREEN, 18))
    if stuck:
        lines.append(("METHOD CHANGE REQUIRED, failed 3 checks in a row: %s" % ", ".join(stuck[:5]), RED, 18))
    if diag:
        lines.append(("Diagnostic rows failing (reported, don't gate): %d" % len(diag), GREY, 18))
    if not g["heldout"]:
        lines.append(("No held-out frame: 4 of the 5 required positives", GOLD, 18))
    if a.note:
        lines.append((a.note, GREEN, 18))
    lines.append(("Score %.3f (reported only, never a verdict). A pass means close on what these rows measure; a person still has to look." % score, GREY, 18))
    images = [("NEW: %s" % a.label, GREEN if not fails else GOLD, cand)]
    if base_img is not None:
        images.insert(0, ("BASE: %s" % doc["base"], GOLD, base_img))
    title = a.title or ("%s vs %s" % (a.label, doc.get("base", "reference")))
    marks = [(bbox(regions[f["region"]]), heat(max(rows[r]["ratio"] for r in f["rows"]))) for f in doc["fix_first"][:8] if f["region"] in regions and f["region"] != "all"]
    write_board(os.path.join(a.out, a.label + "_board.png"), "%s   %s" % (title, datetime.datetime.now().strftime("%I:%M %p %m-%d")), ref, images, worst_box(ref, cand), lines, marks)
    if getattr(a, "rating", None):  # the same loaded images, so the Teacher's board costs no second load
        write_rating(a.rating, ref, cand, regions, a.label, a.title)
    doc["seconds"] = {"check": round((datetime.datetime.now() - t0).total_seconds(), 2)}
    if getattr(a, "capture_seconds", None) is not None:
        doc["seconds"]["capture"] = a.capture_seconds
    json.dump(doc, open(os.path.join(a.out, a.label + ".json"), "w", encoding="utf-8"), indent=1)
    if not getattr(a, "quiet", False):
        report(doc, os.path.join(a.out, a.label + ".json"), getattr(a, "verbose", False))
    return 0 if not fails else 2


def check_batch(a):
    """check with one or more --cand/--label pairs. Several share one Meter and are measured in parallel, then finished one at a time
    in the order given, so each JSON, board and history line is what a lone check in that order would write. Exit: the worst code."""
    if len(a.cand) != len(a.label) or len(set(a.label)) != len(a.label):
        unmeasured("give one unique --label for every --cand")
    one = lambda c, l: argparse.Namespace(**{**vars(a), "cand": c, "label": l})
    used_label(a.gate, a.label)  # pass checks its states itself: several states may share one gate under one label
    if a.rating and len(a.cand) > 1:
        unmeasured("--rating takes one --cand; run rating for each of the others")
    if len(a.cand) == 1:
        return check(one(a.cand[0], a.label[0]))
    idle()
    g = read_gate(a.gate)
    model = g.get("capture", "none")
    ctx = (g, load(g["ref"]), regions_of(g))
    meter = meter_for(g, a.gate, ctx[1], ctx[2])
    cands = [load_cand(c, g) for c in a.cand]
    with ThreadPoolExecutor(min(len(cands), os.cpu_count() or 1)) as ex:
        res = list(ex.map(lambda c: meter.measure(capture(c, model)), cands))
    return max([check(one(c, l), meter, r, ctx) for c, l, r in zip(a.cand, a.label, res)])


def families(fails):
    c = {}
    for r in fails:
        c[family(r)] = c.get(family(r), 0) + 1
    return ", ".join("%s %d" % kv for kv in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


def revert_line(doc, prefix=""):
    bad = ", ".join("%s %d" % kv for kv in sorted(doc["revert_regions"].items(), key=lambda kv: -kv[1]))
    unpinned = [n for n in doc["revert_regions"] if n not in doc["changed_px"]["by_region"]]
    return "%sREVERT ONLY the changes in or next to: %s%s. Keep the rest, then check again under a new label. Changed with no new fails: %s" % (
        prefix, bad, " (%s can't be pinned to one part: undo half the changes and check again)" % ", ".join(unpinned) if unpinned else "", ", ".join(doc["clean_changed_regions"]) or "none")


def report(doc, path, verbose):
    """Stdout for one check. Everything left out here is in the JSON at path."""
    rows, fails, stuck = doc["rows"], doc["fails"], doc["method_change_required"]
    print(json.dumps({k: doc[k] for k in ("label", "verdict", "failing", "gate_rows", "score_reported_only")}))
    if verbose:
        for r in fails[:25]:
            print("FAIL %-34s value %-10s ref %-10s tol %-9s ratio %s" % (r, rows[r]["value"], rows[r]["ref"], rows[r]["tol"], rows[r]["ratio"]))
        if len(fails) > 25:
            print("... and %d more" % (len(fails) - 25))
        if "keep" in doc:
            print("KEEP" if doc["keep"] else "NOT KEPT", "new fails:", doc["newly_failing"][:10], "newly passing:", len(doc["newly_passing"]))
        if stuck:
            print("METHOD CHANGE REQUIRED:", stuck[:10])
        if doc.get("method_change_due"):
            print(DUE % len(doc["method_change_due"]), doc["method_change_due"][:10])
        return
    if fails:
        print("families:", families(fails))
    for r in fails[:5]:
        print("FAIL %s value %s ref %s ratio %s" % (r, rows[r]["value"], rows[r]["ref"], rows[r]["ratio"]))
    if len(fails) > 5:
        print("... %d more in %s" % (len(fails) - 5, path))
    if doc.get("fix_first"):
        print("fix first: " + ", ".join("%s %s (%d rows)" % (f["region"], f["ratio_sum"], len(f["rows"])) for f in doc["fix_first"][:3]))
    if doc.get("adjust_reported_only"):
        print("adjust (advice): " + "; ".join(x["text"] for x in doc["adjust_reported_only"][:4]))
    if "keep" in doc:
        print("KEEP" if doc["keep"] else "NOT KEPT", "new fails: %d %s newly passing: %d" % (len(doc["newly_failing"]), doc["newly_failing"][:5], len(doc["newly_passing"])))
    if doc.get("revert_regions"):
        print(revert_line(doc))
    if stuck:
        print("METHOD CHANGE REQUIRED: %d rows; worst 3: %s" % (len(stuck), ", ".join("%s %s" % (r, rows[r]["ratio"]) for r in stuck[:3])))
    if doc.get("method_change_due"):
        print(DUE % len(doc["method_change_due"]), ", ".join(doc["method_change_due"][:3]))


DUE = "METHOD CHANGE DUE NEXT CHECK (failed 2 in a row; name it with --method-change/--method-rows before checking again, or the history audit fails): %d rows;"


def run_capture(cmd, cwd, log_path, timeout):
    """Returns an error message, or None. Normal priority on purpose: check() drops this process to Idle and a child would inherit it."""
    kw = {"creationflags": subprocess.NORMAL_PRIORITY_CLASS} if os.name == "nt" else {"start_new_session": True}
    with open(log_path, "w", encoding="utf-8") as f:
        p = subprocess.Popen(cmd, shell=True, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, **kw)
        try:
            code = p.wait(timeout)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
            else:
                os.killpg(p.pid, 9)
            p.wait()
            return "capture timed out after %ss, log %s" % (timeout, log_path)
    return None if code == 0 else "capture exited %d, log %s" % (code, log_path)


def fill(template, label, state, output=""):
    return template.replace("{label}", label).replace("{state}", state).replace("{output}", output)


def preflight(path, size):
    """Why this capture can't be graded, or None: it must be readable, the reference size and not one flat colour."""
    try:
        c = np.asarray(Image.open(path).convert("RGB"))
    except OSError as e:
        return "can't read the capture %s: %s" % (path, e)
    if c.shape[:2] != (size[1], size[0]):
        return "the capture is %dx%d, the reference is %dx%d; capture at the reference size, never resize to make it fit" % (c.shape[1], c.shape[0], size[0], size[1])
    if (c == c[0, 0]).all():
        return "the capture is one flat colour %s; the app probably showed nothing" % (tuple(int(x) for x in c[0, 0]),)
    return None


def capture_state(a, st, root, timeout):
    """Captures one state (one at a time, so captures never fight over the app) and pre-flights it. Returns an error or None.
    A timed-out capture is tried once more."""
    name, cand = st["name"], st["output"]
    os.makedirs(st["out"], exist_ok=True)
    os.makedirs(os.path.dirname(cand), exist_ok=True)
    cmd, log = fill(st["capture"], a.label, name, cand), os.path.join(st["out"], a.label + "_capture.log")
    t0 = datetime.datetime.now()
    err = run_capture(cmd, root, log, timeout)
    if err and err.startswith("capture timed out"):
        err = run_capture(cmd, root, log, timeout)
        err = err and err.replace("timed out", "timed out twice", 1)
    st["capture_seconds"] = round((datetime.datetime.now() - t0).total_seconds(), 2)
    if not err and not os.path.isfile(cand):
        err = "capture exited 0 but wrote no file at " + cand
    return err or preflight(cand, st["size"])


def capture_twice(a, st, root, timeout):
    """Captures the state a second time beside the first. Returns how they differ ("N px differ", "second capture failed: ..."), or None if identical."""
    first = st["output"]
    again = os.path.splitext(first)[0] + "_again.png"
    cmd = fill(st["capture"], a.label, st["name"], again)
    if "{output}" not in st["capture"]:
        return None  # the command names its own output, so a second capture would overwrite the first
    err = run_capture(cmd, root, os.path.join(st["out"], a.label + "_capture_again.log"), timeout)
    if err or not os.path.isfile(again):
        return "second capture failed: %s" % (err or "no file")
    try:
        x, y = np.asarray(Image.open(first).convert("RGB")), np.asarray(Image.open(again).convert("RGB"))
    finally:
        with contextlib.suppress(OSError):
            os.remove(again)
    if x.shape != y.shape:
        return "the two captures are different sizes"
    n = int((x != y).any(axis=2).sum())
    return "%d px differ between two captures" % n if n else None


_tl = threading.local()


class ThreadOut:
    """sys.stdout for parallel grading: each thread's prints go to its own buffer, the rest to the real stdout."""
    def __init__(self, base):
        self.base = base

    def write(self, s):
        return (getattr(_tl, "buf", None) or self.base).write(s)

    def flush(self):
        (getattr(_tl, "buf", None) or self.base).flush()


def grade_state(a, st):
    """Checks one captured state. Returns {"name", "doc", "code", "printed"} or {"name", "error"}."""
    name = st["name"]
    args = argparse.Namespace(gate=st["gate"], cand=st["output"], label=a.label, out=st["out"], base=st["base"], title=None, note=a.note, method_change=a.method_change,
                              method_rows=a.method_rows, quiet=not a.verbose, verbose=a.verbose, capture_seconds=st.get("capture_seconds"))
    _tl.buf = buf = io.StringIO()
    try:
        code = check(args)
    except SystemExit:
        return {"name": name, "error": buf.getvalue().strip().replace("UNMEASURED: ", "")}
    except TOOL_ERRORS as e:
        return {"name": name, "error": "%s: %s" % (type(e).__name__, e)}
    finally:
        _tl.buf = None
    return {"name": name, "code": code, "printed": buf.getvalue().rstrip(), "doc": json.load(open(os.path.join(st["out"], a.label + ".json"), encoding="utf-8"))}


def grade_all(a, todo):
    """Grades the captured states in parallel. States sharing a gate run in job order on one thread, since each check reads the gate's history."""
    groups = {}
    for st in todo:
        groups.setdefault(os.path.normcase(os.path.abspath(st["gate"])), []).append(st)
    old, sys.stdout = sys.stdout, ThreadOut(sys.stdout)
    try:
        with ThreadPoolExecutor(max(1, min(len(groups), os.cpu_count() or 1))) as ex:
            done = list(ex.map(lambda grp: [grade_state(a, st) for st in grp], groups.values()))
    finally:
        sys.stdout = old
    return {r["name"]: r for grp in done for r in grp}


def snapshot_files(job, root):
    """The build files job.json lists, as paths under root. Refuses a path outside the job's folder."""
    out = []
    for f in job.get("files", []):
        rel = os.path.relpath(os.path.join(root, f), root)
        if rel.startswith("..") or os.path.isabs(rel):
            unmeasured("files: %s is outside the job's folder" % f)
        out.append(rel)
    return out


def copy_any(src, dst):
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    if os.path.isdir(src):
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        shutil.copy2(src, dst)


LOG_LINE = re.compile(r"^- \S+ \| ([\w.-]+) \| base \S+ \| (\S+(?: KEPT)?) \|.*?(?:\| gained (\d+) )?(?:\| seconds capture ([\d.]+) check ([\d.]+))?$")


def read_log(path):
    """[(label, decision, gained or None, capture s or None, check s or None)] for each pass line in work_log.md."""
    if not os.path.isfile(path):
        return []
    out = []
    for line in open(path, encoding="utf-8"):
        m = LOG_LINE.match(line.rstrip("\n"))
        if m:
            out.append((m[1], m[2], int(m[3]) if m[3] else None, float(m[4]) if m[4] else None, float(m[5]) if m[5] else None))
    return out


def run_pass(a):
    job_path = os.path.abspath(a.job)
    root = os.path.dirname(job_path)
    job = json.load(open(job_path, encoding="utf-8"))
    at = lambda p: os.path.join(root, p)
    out_root, log_path = at(job.get("out", "checks")), at(job.get("work_log", "work_log.md"))
    if not re.fullmatch(r"[\w.-]+", a.label):
        unmeasured("the label may use only letters, digits, _ . and -")
    if not job["states"]:
        unmeasured("job.json lists no states")
    plan = []  # everything is refused here, before the first capture
    for s in job["states"]:
        if not re.fullmatch(r"[\w.-]+", s["name"]):
            unmeasured("bad state name: " + s["name"])
        if "{label}" not in s["output"]:
            unmeasured("state %s: output must contain {label}, or a later capture would overwrite the image a base points to" % s["name"])
        out, cand = os.path.join(out_root, s["name"]), at(fill(s["output"], a.label, s["name"]))
        if os.path.exists(os.path.join(out, a.label + ".json")) or os.path.exists(cand):
            unmeasured("label %s was already used in state %s; use a new label so no earlier result is overwritten" % (a.label, s["name"]))
        base = os.path.join(out, a.base + ".json") if a.base else (at(s["base"]) if s.get("base") else None)
        if base and not os.path.isfile(base):
            unmeasured("state %s has no base at %s" % (s["name"], base))
        size = read_gate(at(s["gate"]))["size"]
        plan.append({"name": s["name"], "gate": at(s["gate"]), "capture": s["capture"], "output": cand, "out": out, "base": base, "size": size})
    if len({p["base"] is None for p in plan}) > 1:
        unmeasured("some states have a base and some don't, so KEEP can't be decided for every state")
    files = snapshot_files(job, root)
    snap = os.path.join(out_root, a.label)
    if files:
        if a.label in {p["name"] for p in plan} or os.path.exists(snap):
            unmeasured("snapshot folder %s is taken (a state of that name, or the label was used); use a new label" % snap)
        missing = [f for f in files if not os.path.exists(at(f))]
        if missing:
            unmeasured("files listed in job.json are missing: " + ", ".join(missing))
        for f in files:
            copy_any(at(f), os.path.join(snap, f))
    errors, unstable = {}, []
    for st in plan:  # captures one at a time; grading waits until every capture is done
        e = capture_state(a, st, root, job.get("capture_timeout", 120))
        if e:
            errors[st["name"]] = {"name": st["name"], "error": e}
        elif st["base"] is None:  # first pass: capture again, so a capture that changes by itself shows up before it costs rounds
            n = capture_twice(a, st, root, job.get("capture_timeout", 120))
            if n:
                unstable.append("%s %s" % (st["name"], n))
    graded = grade_all(a, [st for st in plan if st["name"] not in errors])
    results = [errors.get(st["name"]) or graded[st["name"]] for st in plan]
    if a.verbose:
        for r in results:
            if "printed" in r:
                print("== " + r["name"])
                print(r["printed"])
    bad = [r for r in results if "error" in r]
    good = [r for r in results if "doc" in r]
    if plan[0]["base"]:
        decision = "KEEP" if not bad and all(r["doc"]["keep"] for r in good) else "NOT KEPT"
    else:
        decision = "UNMEASURED" if bad else "BASELINE"
    code = 3 if bad else max(r["code"] for r in good)
    for r in results:
        if "error" in r:
            print("%s: UNMEASURED %s" % (r["name"], r["error"]))
            continue
        d = r["doc"]
        kept = (" %s new %d gained %d" % ("KEEP" if d["keep"] else "NOT KEPT", len(d["newly_failing"]), len(d["newly_passing"]))) if "keep" in d else ""
        print("%s: %s %d/%d%s%s" % (r["name"], d["verdict"], d["failing"], d["gate_rows"], kept, " | " + families(d["fails"]) if d["fails"] else ""))
        if d.get("revert_regions"):
            print(revert_line(d, "  %s: " % r["name"]))
    if not a.verbose:
        worst = sorted(((r["doc"]["rows"][f]["ratio"], r["name"], f) for r in good for f in r["doc"]["fails"]), key=lambda x: -x[0])
        for ratio, name, f in worst[:5]:
            row = next(r for r in good if r["name"] == name)["doc"]["rows"][f]
            print("FAIL %s/%s value %s ref %s ratio %s" % (name, f, row["value"], row["ref"], ratio))
        stuck = sorted(((r["doc"]["rows"][f]["ratio"], r["name"], f) for r in good for f in r["doc"]["method_change_required"]), key=lambda x: -x[0])
        if stuck:
            print("METHOD CHANGE REQUIRED: %d rows; worst 3: %s" % (len(stuck), ", ".join("%s/%s %s" % (n, f, ratio) for ratio, n, f in stuck[:3])))
        due = ["%s/%s" % (r["name"], f) for r in good for f in r["doc"].get("method_change_due", [])]
        if due:
            print(DUE % len(due), ", ".join(due[:3]))
        first = sorted(((f["ratio_sum"], r["name"], f["region"], len(f["rows"])) for r in good for f in r["doc"].get("fix_first", [])), key=lambda x: -x[0])
        if first:
            print("fix first: " + ", ".join("%s/%s %s (%d rows)" % (n, reg, s, k) for s, n, reg, k in first[:3]))
    for u in unstable:
        print("WARNING: the capture isn't repeatable (%s): rows can flip with no change to the build. Fix the seeds, timing or animation first." % u)
    print("PASS %s: %s exit %d. Detail and boards: %s" % (a.label, decision, code, os.path.join(out_root, "<state>", a.label + ".json")))
    parts = ["%s UNMEASURED" % r["name"] if "error" in r else "%s %d/%d new %d" % (r["name"], r["doc"]["failing"], r["doc"]["gate_rows"], len(r["doc"].get("newly_failing", []))) for r in results]
    base_name = a.base or (os.path.basename(plan[0]["base"])[:-5] if plan[0]["base"] else "none")
    gained = sum(len(r["doc"].get("newly_passing", [])) for r in good)
    secs = (sum(st.get("capture_seconds", 0) for st in plan), sum(r["doc"]["seconds"]["check"] for r in good))
    with open(log_path, "a", encoding="utf-8") as f:
        f.write("- %s | %s | base %s | %s | %s | %s%s | gained %d | seconds capture %.1f check %.1f\n" % (datetime.datetime.now().isoformat(timespec="seconds"), a.label, base_name, {"KEEP": "KEPT"}.get(decision, decision), "; ".join(parts),
                " ".join(a.note.split()), " | method: " + a.method_change if a.method_change else "", gained, secs[0], secs[1]))
    kept = [x for x in read_log(log_path) if x[1] == "KEPT" and x[2] is not None][-2:]
    if decision == "KEEP" and len(kept) == 2 and not any(x[2] for x in kept):
        print("WARNING (advice): no row newly passing in the last 2 KEPT passes (%s); the method may be stuck" % ", ".join(x[0] for x in kept))
    return code


def revert(a):
    """Restores the build files job.json lists from the snapshot pass <label> made."""
    job_path = os.path.abspath(a.job)
    root = os.path.dirname(job_path)
    job = json.load(open(job_path, encoding="utf-8"))
    files = snapshot_files(job, root)
    snap = os.path.join(root, job.get("out", "checks"), a.to)
    if not files:
        unmeasured("job.json lists no files, so there is nothing to restore")
    missing = [f for f in files if not os.path.exists(os.path.join(snap, f))]
    if missing:
        unmeasured("no snapshot of %s in %s" % (", ".join(missing), snap))
    for f in files:
        copy_any(os.path.join(snap, f), os.path.join(root, f))
    print("restored %d files from %s" % (len(files), snap))
    return 0


def status(a):
    """Where a job stands, from its own files, so a stopped Worker (crash or usage limit) picks up where it was."""
    job_path = os.path.abspath(a.job)
    root = os.path.dirname(job_path)
    job = json.load(open(job_path, encoding="utf-8"))
    log = read_log(os.path.join(root, job.get("work_log", "work_log.md")))
    kept = [x for x in log if x[1] in ("KEPT", "BASELINE")]
    print("passes: %d, last: %s (%s)" % (len(log), log[-1][0] if log else "none", log[-1][1] if log else "-"))
    print("build on: %s" % (kept[-1][0] if kept else "nothing yet: run the first pass with no --base"))
    for s in job["states"]:
        gp = os.path.join(root, s["gate"])
        g = json.load(open(os.path.join(gp, "gate.json"), encoding="utf-8")) if os.path.isfile(os.path.join(gp, "gate.json")) else None  # raw: status reports, it never grades
        res = os.path.join(root, job.get("out", "checks"), s["name"], (kept[-1][0] if kept else "") + ".json")
        d = json.load(open(res, encoding="utf-8")) if kept and os.path.isfile(res) else None
        print("%s: gate %s; %s" % (s["name"], g["digest"][:12] if g else "NOT FROZEN", "%s %d/%d failing" % (d["verdict"], d["failing"], d["gate_rows"]) if d else "no kept result"))
    if job.get("files") and kept:
        print("revert to it with: revert --job %s --to %s" % (a.job, kept[-1][0]))
    return 0


def timing(a):
    """Totals a job's seconds by phase from work_log.md."""
    rows = [x for x in read_log(a.log) if x[3] is not None]
    if not rows:
        unmeasured("no timed pass lines in " + a.log)
    cap, chk = sum(x[3] for x in rows), sum(x[4] for x in rows)
    for x in rows:
        print("%-12s capture %7.1f s  check %7.1f s" % (x[0], x[3], x[4]))
    print(json.dumps({"passes": len(rows), "capture_s": round(cap, 1), "check_s": round(chk, 1), "total_s": round(cap + chk, 1)}))
    return 0


def rating(a):
    g = read_gate(a.gate)
    write_rating(a.out, load(g["ref"]), load_cand(a.cand, g), regions_of(g), a.label, a.title)


def write_rating(out, ref, cand, regions, label, title=None):
    regions = [(k, v) for k, v in regions.items() if k != "all"]
    picks = []
    for name, m in regions[:9]:
        x0, y0, x1, y1 = bbox(m)
        picks.append((name, x0, y0, x1, y1))
    x0, y0, x1, y1 = worst_box(ref, cand)
    picks.append(("largest difference", x0, y0, x1, y1))
    pw, pad = 600, 12
    full = [panel(ref, pw), panel(cand, pw)]
    cell = (pw - pad) // 2
    rows = (len(picks) + 1) // 2
    crop_h = 300
    height = 56 + full[0].height + 40 + rows * (crop_h + 34)
    board = Image.new("RGB", (2 * pw + 3 * pad, height), BG)
    d = ImageDraw.Draw(board)
    d.text((pad, 14), wrap((title or "Rating board: Reference vs %s" % label) + "   " + datetime.datetime.now().strftime("%I:%M %p %m-%d"), 100), font=font(24), fill=WHITE)
    board.paste(full[0], (pad, 52))
    board.paste(full[1], (2 * pad + pw, 52))
    d.text((pad + 4, 56 + full[0].height), "Reference", font=font(18), fill=WHITE)
    d.text((2 * pad + pw + 4, 56 + full[0].height), label, font=font(18), fill=GREEN)
    top = 56 + full[0].height + 34
    for i, (name, x0, y0, x1, y1) in enumerate(picks):
        col, row = i % 2, i // 2
        x, y = pad + col * (pw + pad), top + row * (crop_h + 34)
        d.text((x, y), "%d. %s  (left: Reference, right: %s)" % (i + 1, name, label), font=font(15), fill=GOLD)
        for j, img in enumerate((ref, cand)):
            c = Image.fromarray(img[y0:y1, x0:x1])
            f = min(cell / c.width, crop_h / c.height)
            board.paste(c.resize((round(c.width * f), round(c.height * f)), Image.LANCZOS), (x + j * (cell + pad), y + 24))
    board.save(out, compress_level=1)
    print(json.dumps({"rating_board": out, "zooms": len(picks)}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("qualify")
    q.add_argument("--ref", required=True); q.add_argument("--out", required=True); q.add_argument("--heldout"); q.add_argument("--regions"); q.add_argument("--capture", default="none"); q.add_argument("--rows", action="append")
    c = sub.add_parser("check")
    c.add_argument("--gate", required=True); c.add_argument("--cand", required=True, action="append"); c.add_argument("--label", required=True, action="append"); c.add_argument("--out", required=True)
    c.add_argument("--base"); c.add_argument("--title"); c.add_argument("--note"); c.add_argument("--method-change", dest="method_change"); c.add_argument("--method-rows", dest="method_rows"); c.add_argument("--verbose", action="store_true")
    c.add_argument("--rating", help="also write the rating board to this path (one --cand only)")
    p = sub.add_parser("pass")
    p.add_argument("--job", required=True); p.add_argument("--label", required=True); p.add_argument("--note", required=True); p.add_argument("--base"); p.add_argument("--method-change", dest="method_change"); p.add_argument("--method-rows", dest="method_rows"); p.add_argument("--verbose", action="store_true")
    r = sub.add_parser("rating")
    r.add_argument("--gate", required=True); r.add_argument("--cand", required=True); r.add_argument("--label", required=True); r.add_argument("--out", required=True); r.add_argument("--title")
    ec = sub.add_parser("estimate-capture")
    ec.add_argument("--video"); ec.add_argument("--time", type=float, default=1e9); ec.add_argument("--ref"); ec.add_argument("--image")
    d = sub.add_parser("digest")
    d.add_argument("--gate", required=True)
    rv = sub.add_parser("revert")
    rv.add_argument("--job", required=True); rv.add_argument("--to", required=True)
    tm = sub.add_parser("timing")
    tm.add_argument("--log", required=True)
    ss = sub.add_parser("status")
    ss.add_argument("--job", required=True)
    a = ap.parse_args()
    if a.cmd == "qualify":
        qualify(a)
    elif a.cmd == "check":
        sys.exit(check_batch(a))
    elif a.cmd == "pass":
        sys.exit(run_pass(a))
    elif a.cmd == "revert":
        sys.exit(revert(a))
    elif a.cmd == "timing":
        sys.exit(timing(a))
    elif a.cmd == "status":
        sys.exit(status(a))
    elif a.cmd == "rating":
        rating(a)
    elif a.cmd == "estimate-capture":
        estimate_capture(a)
    else:
        print(read_gate(a.gate)["digest"])


if __name__ == "__main__":
    try:
        main()
    except TOOL_ERRORS as e:  # a tool error is UNMEASURED, never a pass
        unmeasured("%s: %s" % (type(e).__name__, e))
```
