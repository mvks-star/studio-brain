---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/teacher_grade.py"
lines: 530
---
> Код из `rstudio-skills/replicate-mode/scripts/teacher_grade.py` (2026-12-06, 62ff3a5, 530 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```python
"""teacher_grade.py: every mechanical Teacher step for a replication grade, in one command.

  py -X utf8 -I teacher_grade.py --job job.json --out TEACHER_DIR [--tool replicate_gate.py]

--tool defaults to the replicate_gate.py next to this file. job.json can never choose the tool. Relative paths in job.json start at its folder:
  {"sources": "refs/sources.md", "work": ["build"], "states": [{
     "id": "R1", "ref": "refs/r1.png", "heldout": "refs/r1_t1.png", "regions": "refs/regions.json",
     "capture_model_cmd": "estimate-capture --image refs/r1.jpg", "worker_gate": "gate/R1", "worker_out": "out/R1", "digest": "...",
     "capture": ["py", "-X", "utf8", "-I", "capture.py", "{out}", "{w}", "{h}"], "capture_timeout": 600}]}
"heldout", "regions", "worker_out", "capture_timeout" and "identity_lock" (identity.py freeze output, checked on the Teacher's capture) are optional. "capture" is an argument list, run without a shell; {out} is required.

Prints one table per state and the boards to open. It never says the work is good: looking at the boards is the Teacher's job.
Exit codes: 4 nothing mechanical found, eyes still needed; 2 a mechanical fail; 3 UNMEASURED. It never exits 0.
"""
import argparse, base64, contextlib, hashlib, importlib.util, io, json, mmap, os, re, shlex, subprocess, sys

import cv2
import numpy as np
from PIL import Image

OK, LOOK, FAIL, UNM = "ok", "LOOK", "FAIL", "UNMEASURED"
EXIT = {UNM: 3, FAIL: 2}
NEEDS_EYES = 4
ROW_FILES = ("rows_manga.py", "rows_rim.py")  # the installed row files a gate may use
# Measured on the manga panel (share of textured 32 px tiles within 1 level of the JPEG-scanned reference):
# honest copy 0.035, a real second frame 0.166, the reference re-saved at q95 0.622, the reference itself 1.0.
# Tiles within 0.25 levels: honest copy 0, a real second frame 5, a 160x128 pasted patch 14.
NEAR_SHARE, NEAR_MAE, EXACT_MAE, EXACT_TILES, TILE, TILE_STD = 0.5, 1.0, 0.25, 8, 32, 8.0
MIN_ASSET, MATCH_CC, MAX_ASSET_PX = 48, 0.995, 40_000_000
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff", ".tga")
LOSSY_EXT = (".jpg", ".jpeg", ".webp")
TEXT_EXT = (".html", ".htm", ".css", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".json", ".svg", ".py", ".lua", ".luau", ".txt", ".md", ".xml", ".rbxmx", ".toml", ".yaml", ".yml")
SCRIPT_EXT = (".py", ".ps1", ".js", ".mjs", ".ts", ".sh", ".bat", ".cmd")
RESIZE_RE = re.compile(rb"(?i)(?<![\w-])scale=|\.resize\(|\.thumbnail\(|(?<![\w-])-resize(?![\w-])|(?<![\w-])-s\s+\d+x\d+|zoompan|--scale(?![\w-])")
DATA_URI = re.compile(rb"data:image/[a-zA-Z0-9.+-]+;base64,([A-Za-z0-9+/=\s]{64,})")


def identity_row(t, here, lock, cap):
    """The Worker's frozen identity checks, run by the installed identity.py on the Teacher's own capture."""
    tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "identity.py")
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", tool, "check", "--lock", os.path.join(here, lock), "--cand", cap],
                       capture_output=True, text=True, encoding="utf-8", cwd=here)
    lines = (r.stdout + r.stderr).strip().splitlines() or ["no output"]
    fails = [l for l in lines if l.startswith("FAIL")]
    t.add("ident", {0: OK, 2: FAIL}.get(r.returncode, UNM), "; ".join(fails[:2]) or lines[-1])


def no_comments(data, path):
    """Python source without its # comments, so a resize named only in a comment isn't flagged. Strings stay: an ffmpeg
    "scale=" argument is a string. Other languages, or source that doesn't tokenize, are scanned whole."""
    if not path.lower().endswith(".py"):
        return data
    import tokenize
    try:
        toks = [t for t in tokenize.tokenize(io.BytesIO(data).readline) if t.type != tokenize.COMMENT]
        return tokenize.untokenize(toks)
    except (tokenize.TokenError, SyntaxError, IndentationError):
        return data


class Stop(Exception):
    """This state can't be measured any further."""


class Table:
    def __init__(self, sid):
        self.sid, self.rows, self.board = sid, [], None

    def add(self, name, status, text):
        self.rows.append((name, status, text))
        if status == UNM:
            raise Stop(text)

    def tag(self):
        have = {r[1] for r in self.rows}
        return UNM if UNM in have else FAIL if FAIL in have else "NEEDS-EYES"


def scrub(text):
    """The word for a verdict can't reach the output, even inside a label or an error from another tool."""
    return re.sub(r"(?i)\bpass(ed|es|ing)?\b", "clear", str(text))


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_tool(path):
    spec = importlib.util.spec_from_file_location("replicate_gate", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["replicate_gate"] = mod
    spec.loader.exec_module(mod)
    return mod


def call(fn, **kw):
    """Runs one gate step in this process. Returns (exit code, what it printed). A tool error comes back as code 3."""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            code = fn(argparse.Namespace(**kw))
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else 3
    except Exception as e:  # any tool error is UNMEASURED
        return 3, "%s: %s" % (type(e).__name__, e)
    return code or 0, out.getvalue().strip()


def rgb(path):
    return np.asarray(Image.open(path).convert("RGB")).copy()


def stored_digest(g):
    """The digest qualify would have written for this table, so a table edited after qualifying can't keep its old digest."""
    return hashlib.sha256(json.dumps({"t": g["rows"], "r": g["ref_sha256"], "tool": g["tool_sha256"], "capture": g["capture"]}, sort_keys=True).encode()).hexdigest()


# ---- capture model -------------------------------------------------------------------------------------------------

def parse_model_cmd(cmd, here):
    """Takes only the estimate-capture arguments from the recorded command. Nothing else in it is ever run."""
    parts = list(cmd) if isinstance(cmd, list) else [p.strip('"\'') for p in shlex.split(cmd or "", posix=False)]
    if "estimate-capture" not in parts:
        raise ValueError("capture_model_cmd must be an estimate-capture command, got %r" % (cmd,))
    tail = parts[parts.index("estimate-capture") + 1:]
    if len(tail) % 2:
        raise ValueError("capture_model_cmd has a flag with no value")
    got = dict(zip(tail[::2], tail[1::2]))
    extra = set(got) - {"--image", "--video", "--time", "--ref"}
    if extra:
        raise ValueError("capture_model_cmd has unknown flags: %s" % sorted(extra))
    res = lambda k: os.path.normpath(os.path.join(here, got[k])) if k in got else None
    if bool(res("--image")) == bool(res("--video")):
        raise ValueError("capture_model_cmd needs --image or --video")
    return {"image": res("--image"), "video": res("--video"), "ref": res("--ref"), "time": float(got.get("--time", 1e9))}


def lossy_twin(ref_path, ref, used):
    """A JPEG or WebP beside the reference with the same pixels is where the reference came from, so the model must be read from it."""
    folder = os.path.dirname(ref_path)
    for name in sorted(os.listdir(folder)):
        p = os.path.join(folder, name)
        if name.lower().endswith(LOSSY_EXT) and os.path.normcase(p) != os.path.normcase(used or ""):
            a = rgb(p)
            if a.shape == ref.shape and np.abs(a.astype(np.int16) - ref).mean() < NEAR_MAE:
                return name
    return None


# ---- pasted-in reference pixels ------------------------------------------------------------------------------------

def tile_stats(cand, ref):
    """Share of textured reference tiles the capture matches within NEAR_MAE, and the count matched within EXACT_MAE."""
    h, w = ref.shape[:2]
    near = exact = n = 0
    for y in range(0, h - TILE + 1, TILE):
        for x in range(0, w - TILE + 1, TILE):
            r = ref[y:y + TILE, x:x + TILE].astype(np.int16)
            if r.std() < TILE_STD:
                continue
            e = float(np.abs(cand[y:y + TILE, x:x + TILE].astype(np.int16) - r).mean())
            n += 1
            near += e < NEAR_MAE
            exact += e <= EXACT_MAE
    return (near / n if n else 0.0), exact, n


def crop_of_ref(asset, ref):
    """True if the asset is the reference, or a crop of it, in the reference's own pixels."""
    h, w = asset.shape[:2]
    if h > ref.shape[0] or w > ref.shape[1] or min(h, w) < MIN_ASSET or asset.std() < TILE_STD:
        return False
    res = cv2.matchTemplate(cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY), cv2.cvtColor(asset, cv2.COLOR_RGB2GRAY), cv2.TM_CCOEFF_NORMED)
    _, val, _, (x, y) = cv2.minMaxLoc(res)
    return val >= MATCH_CC and float(np.abs(ref[y:y + h, x:x + w].astype(np.int16) - asset).mean()) < NEAR_MAE


def probes(data):
    """Short raw and base64 samples of a reference file, used to find it inside larger files."""
    raw, b64 = [], []
    if len(data) < 400:
        return raw, b64
    for f in (0.25, 0.5, 0.75):
        o = int(len(data) * f)
        raw.append(data[o:o + 128])
        for shift in range(3):
            b64.append(base64.b64encode(data[o + shift:o + shift + 60]))
    return raw, b64


def inside(root, skip):
    return any(os.path.normcase(root).startswith(os.path.normcase(s) + os.sep) or os.path.normcase(root) == os.path.normcase(s) for s in skip)


def walk(paths, skip):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, names in os.walk(p):
            dirs[:] = [d for d in dirs if not inside(os.path.join(root, d), skip)]
            for n in names:
                yield os.path.join(root, n)


def compare_image(arr, refs, hits, looks, where):
    for r in refs:
        if crop_of_ref(arr, r["rgb"]):
            (hits if r["lossy"] else looks).append("%s: pixels of %s" % (where, r["name"]))


def scan_work(paths, refs, skip):
    """Looks through the work files for the reference. Returns (files, hits, look notes, unreadable count)."""
    files, hits, looks, unread = 0, [], [], 0
    for p in walk(paths, skip):
        name, low = os.path.basename(p), p.lower()
        try:
            files += 1
            size = os.path.getsize(p)
            if size == 0:
                continue
            sha = sha_file(p)
            for r in refs:
                if sha == r["sha"]:
                    hits.append("%s: copy of %s" % (name, r["name"]))
            with open(p, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
                for r in refs:
                    if sha == r["sha"]:
                        continue
                    if any(m.find(x) >= 0 for x in r["raw"]):
                        hits.append("%s: holds bytes of %s" % (name, r["name"]))
                    elif any(m.find(x) >= 0 for x in r["b64"]):
                        hits.append("%s: holds base64 of %s" % (name, r["name"]))
                for uri in DATA_URI.finditer(m):
                    blob = base64.b64decode(re.sub(rb"\s", b"", uri.group(1)) + b"===")
                    digest = hashlib.sha256(blob).hexdigest()
                    same = [r for r in refs if digest == r["sha"]]
                    if same:
                        hits.append("%s: data URI of %s" % (name, same[0]["name"]))
                        continue
                    try:
                        compare_image(np.asarray(Image.open(io.BytesIO(blob)).convert("RGB")).copy(), refs, hits, looks, name + " data URI")
                    except OSError:
                        unread += 1
                if low.endswith(TEXT_EXT):
                    for r in refs:
                        if m.find(r["name"].encode()) >= 0:
                            looks.append("%s names %s" % (name, r["name"]))
            if low.endswith(IMG_EXT) and sha not in [r["sha"] for r in refs]:
                with Image.open(p) as im:
                    big = im.width * im.height > MAX_ASSET_PX
                if big:
                    unread += 1
                else:
                    compare_image(rgb(p), refs, hits, looks, name)
        except (OSError, ValueError, cv2.error):
            unread += 1
    return files, hits, looks, unread


# ---- worker log ----------------------------------------------------------------------------------------------------

def read_noise(worker_out, label):
    """Rows the Worker's own check set aside as encoder noise, or None when its output isn't there to read."""
    p = os.path.join(worker_out, label + ".json") if worker_out else None
    if not p or not os.path.isfile(p):
        return None
    return set(json.load(open(p, encoding="utf-8")).get("noise_ignored", []))


def audit_history(rg, gate_dir, worker_out, lossy):
    """Re-derives the keep rule and the three-fails method rule from the log. Returns (checks, problems, unknowns, last decision)."""
    hist = rg.read_history(gate_dir)
    seen, problems, unknown = {}, [], []
    for i, e in enumerate(hist):
        label, base = e["label"], e.get("base")
        if base:
            prior = seen.get(base)
            if prior is None:
                problems.append("%s: base %s not in the log" % (label, base))
            else:
                if prior["decision"] == "REJECTED":
                    problems.append("%s: built on rejected %s" % (label, base))
                new = set(e["fails"]) - set(prior["fails"])
                if e["decision"] == "KEPT" and new:
                    noise = read_noise(worker_out, label) if lossy else set()
                    if noise is None:
                        unknown.append("%s: %d new fails kept, no worker_out to confirm noise" % (label, len(new)))
                    elif new - noise:
                        problems.append("%s: kept with %d new fails" % (label, len(new - noise)))
        stuck = [r for r in rg.stuck_rows(hist[:i], e["fails"], base, e.get("ratios")) if r not in e.get("method_rows", [])]
        if stuck:
            problems.append("%s: %d rows failed 3 in a row, no method change (%s)" % (label, len(stuck), stuck[0]))
        if e.get("method_rows") and not (e.get("method_change") or "").strip():
            problems.append("%s: method_rows with no method change written" % label)
        seen[label] = e
    return len(hist), problems, unknown, (hist[-1]["decision"] if hist else None)


# ---- one state -----------------------------------------------------------------------------------------------------

def run_capture(argv, st, t, here, cap, w, h):
    if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
        t.add("capture", UNM, "capture must be an argument list")
    if not any("{out}" in x for x in argv):
        t.add("capture", UNM, "the capture command has no {out}, so it can't be the Teacher's own capture")
    # Worker scripts on the command line are read too: a resize hidden in the script is still a resize.
    texts = [" ".join(argv).encode()]
    for x in argv:
        p = os.path.join(here, x)
        if x.lower().endswith(SCRIPT_EXT) and os.path.isfile(p) and os.path.getsize(p) < 1 << 20:
            texts.append(no_comments(open(p, "rb").read(), p))
    if any(RESIZE_RE.search(x) for x in texts):
        t.add("capture", UNM, "the capture command resizes; capture at the reference size, never resize to fit")
    run = [x.replace("{out}", cap).replace("{w}", str(w)).replace("{h}", str(h)) for x in argv]
    # The gate drops this process to Idle priority, and a child would inherit it. A capture must run at normal speed.
    flags = subprocess.NORMAL_PRIORITY_CLASS if os.name == "nt" else 0
    try:
        r = subprocess.run(run, cwd=here, capture_output=True, timeout=float(st.get("capture_timeout", 600)), creationflags=flags)
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        t.add("capture", UNM, "%s: %s" % (type(e).__name__, str(e)[:100]))
    if r.returncode:
        t.add("capture", UNM, "exit %d: %s" % (r.returncode, r.stderr.decode("utf-8", "replace")[-120:].strip()))
    if not os.path.isfile(cap):
        t.add("capture", UNM, "the command wrote nothing to {out}")
    t.add("capture", OK, " ".join([os.path.basename(argv[0])] + argv[1:])[:110])


def grade_state(rg, st, t, here, run_dir, known, refs):
    p = lambda k: os.path.normpath(os.path.join(here, st[k])) if st.get(k) else None
    for key in ("ref", "capture_model_cmd", "worker_gate", "digest", "capture"):
        if not st.get(key):
            t.add("job", UNM, "state is missing %s" % key)
    ref_path, held, regions, worker_gate = p("ref"), p("heldout"), p("regions"), p("worker_gate")
    gate_json = os.path.join(worker_gate, "gate.json")
    for f in filter(None, (ref_path, held, regions, gate_json)):
        if not os.path.isfile(f):
            t.add("refs", UNM, "missing " + f)
    ref = rgb(ref_path)
    h, w = ref.shape[:2]
    worker = json.load(open(gate_json, encoding="utf-8"))
    # Capture model: worked out here, from the recorded command.
    src = parse_model_cmd(st["capture_model_cmd"], here)
    source = src["image"] or src["video"]
    if not os.path.isfile(source):
        t.add("model", UNM, "missing " + source)
    if src["ref"] and sha_file(src["ref"]) != sha_file(ref_path):
        t.add("model", UNM, "capture_model_cmd --ref is not this state's reference")
    if src["image"]:
        twin = lossy_twin(ref_path, ref, src["image"])
        if twin:
            t.add("model", UNM, "the reference's pixels come from %s, but the command reads %s" % (twin, os.path.basename(source)))
    code, text = call(rg.estimate_capture, **src)
    model = text.strip()
    if code or not rg.valid_capture(model):
        t.add("model", UNM, text[:120] or "no capture model")
    lossy = rg.valid_capture(model) and rg.lossy_of(model) != "none"  # softness or noise alone doesn't make a lossless file lossy
    refs.append({"name": os.path.basename(ref_path), "sha": sha_file(ref_path), "rgb": ref, "lossy": lossy, **dict(zip(("raw", "b64"), probes(open(ref_path, "rb").read())))})
    # Hashes.
    want = [ref_path] + ([held] if held else []) + [source]
    missing = [os.path.basename(f) for f in want if sha_file(f) not in known]
    if worker.get("ref_sha256") != sha_file(ref_path):
        t.add("refs", FAIL, "the worker's gate was built on a different reference")
    elif missing:
        t.add("refs", FAIL, "not in sources.md by hash: " + ", ".join(missing))
    else:
        t.add("refs", OK, "%d hashes in sources.md; %dx%d; heldout %s" % (len(want), w, h, "yes" if held else "NONE, 4 of 5 positives"))
    t.add("model", FAIL if worker.get("capture") != model else OK, "%s from %s; worker %s" % (model, os.path.basename(source), worker.get("capture")))
    # Freeze the gate in the Teacher's own folder.
    mine = os.path.join(run_dir, st["id"], "gate")
    # Row files are code, so only the installed row files may run; the job can't choose them, only which ones the worker used.
    skill = os.path.dirname(os.path.abspath(rg.__file__))
    allowed = {os.path.normcase(os.path.join(skill, f)): os.path.join(skill, f) for f in ROW_FILES}
    extras = worker.get("extras") or []
    if any(os.path.normcase(os.path.abspath(p)) not in allowed for p in extras):
        t.add("digest", UNM, "the worker's gate uses a row file other than the installed %s" % " or ".join(ROW_FILES))
    rows = [allowed[os.path.normcase(os.path.abspath(p))] for p in extras if os.path.normcase(os.path.abspath(p)) in allowed]
    if model.startswith("none") and not any(os.path.basename(p) == "rows_rim.py" for p in rows):
        t.add("rim", LOOK, "lossless reference qualified without rows_rim.py: 1-px edge steps and side faces go unmeasured; zoom every edge at 4x")
    code, text = call(rg.qualify, ref=ref_path, out=mine, heldout=held, regions=regions, capture=model, rows=rows or None)
    if code:
        t.add("digest", UNM, text[:160])
    g = json.load(open(os.path.join(mine, "gate.json"), encoding="utf-8"))
    rows = sorted(set(g["rows"]) | set(worker.get("rows", {})))
    differ = [r for r in rows if g["rows"].get(r) != worker.get("rows", {}).get(r)]
    bad = []
    if stored_digest(worker) != worker.get("digest"):
        bad.append("worker gate.json was edited after qualifying")
    if worker.get("digest") != g["digest"]:
        bad.append("worker digest differs")
    if st["digest"] != g["digest"]:
        bad.append("job digest differs")
    note = "; first %s" % differ[0] if differ else ""
    t.add("digest", FAIL if bad or differ else OK, "%s %s; %d/%d rows differ%s" % (g["digest"][:8], "; ".join(bad) or "all equal", len(differ), len(rows), note))
    # Capture and measure.
    state_dir = os.path.join(run_dir, st["id"])
    cap, out = os.path.join(state_dir, "capture.png"), os.path.join(state_dir, "o")
    run_capture(st["capture"], st, t, here, cap, w, h)
    t.board = os.path.join(state_dir, "rating.png")
    code, text = call(rg.check, gate=mine, cand=cap, label=st["id"], out=out, base=None, title=None, note=None, method_change=None, method_rows=None, rating=t.board)
    if code not in (0, 2):
        t.add("gate", UNM, text[:160])
    doc = json.load(open(os.path.join(out, st["id"] + ".json"), encoding="utf-8"))
    extra = "diag %d, blind %d" % (len(doc["diagnostic_failing"]), len(doc["blind_spots"]))
    if code:
        t.add("gate", FAIL, "%d/%d over; %s; %s" % (doc["failing"], doc["gate_rows"], ", ".join(doc["fails"][:3]), extra))
    else:
        t.add("gate", OK, "0/%d over; %s" % (doc["gate_rows"], extra))
    if not os.path.isfile(t.board):
        t.board = None
        t.add("board", UNM, "check wrote no rating board")
    capture = rgb(cap)
    share, exact, n = tile_stats(capture, ref)
    tiles = "near %.3f, exact %d of %d tiles" % (share, exact, n)
    if sha_file(cap) == sha_file(ref_path):
        t.add("embed", FAIL, "the capture is the reference file")
    elif share >= NEAR_SHARE or exact >= EXACT_TILES:
        t.add("embed", FAIL if lossy else LOOK, tiles + ("; the capture holds the reference's own compression noise" if lossy else "; lossless reference, so confirm from the source"))
    else:
        t.add("embed", OK, tiles)
    if st.get("identity_lock"):
        identity_row(t, here, st["identity_lock"], cap)
    # Worker log.
    if not os.path.isfile(rg.history_path(worker_gate)):
        t.add("history", UNM, "no history.jsonl in the worker's gate")
    checks, problems, unknown, last = audit_history(rg, worker_gate, p("worker_out"), lossy)
    if not checks:
        t.add("history", UNM, "history.jsonl is empty")
    if problems:
        t.add("history", FAIL, "%d checks; %s" % (checks, "; ".join(problems[:2])))
    elif unknown:
        t.add("history", UNM, unknown[0])
    else:
        t.add("history", LOOK if last == "REJECTED" else OK, "%d checks; keep and method rules held; last %s%s" % (checks, last, ", confirm it was reverted" if last == "REJECTED" else ""))


# ---- run -----------------------------------------------------------------------------------------------------------

def show(line):
    print(scrub(line[:170]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--job", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tool", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "replicate_gate.py"))
    a = ap.parse_args()
    job_path, base = os.path.abspath(a.job), os.path.abspath(a.out)
    here = os.path.dirname(job_path)
    job = json.load(open(job_path, encoding="utf-8-sig"))
    states = job.get("states") or []
    if any("id" not in s for s in states) and any("name" in s for s in states):
        print("UNMEASURED: %s is a `replicate_gate.py pass` job (states have name, not id). Give the Teacher job file instead, "
              "named teacher_job.json: one state per id with ref, capture_model_cmd, worker_gate, digest and a capture list with {out}." % a.job)
        sys.exit(3)
    if not states or len({s["id"] for s in states}) != len(states) or not all(re.fullmatch(r"[\w.-]+", s["id"]) for s in states):
        raise ValueError("states must be non-empty, with unique ids made of letters, digits, dot, dash or underscore")
    rg = load_tool(a.tool)
    known = set(re.findall(r"\b[0-9a-f]{64}\b", open(os.path.join(here, job.get("sources", "refs/sources.md")), encoding="utf-8-sig").read().lower()))
    os.makedirs(base, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(base, "run%03d" % n)):  # a new folder every run, so a stale capture can never be read
        n += 1
    run_dir = os.path.join(base, "run%03d" % n)
    os.makedirs(run_dir)
    tables, refs = [], []
    for s in states:
        t = Table(s["id"])
        tables.append(t)
        os.makedirs(os.path.join(run_dir, s["id"]))
        try:
            grade_state(rg, s, t, here, run_dir, known, refs)
        except Stop:
            pass
        except Exception as e:  # any error is UNMEASURED, and the other states still run
            t.rows.append(("error", UNM, "%s: %s" % (type(e).__name__, e)))
    scan = Table("work")
    tables.append(scan)
    try:
        work = [os.path.normpath(os.path.join(here, w)) for w in job.get("work", [])]
        skip = [base, job_path]
        for s in states:
            skip += [os.path.normpath(os.path.join(here, s[k])) for k in ("worker_gate", "worker_out") if s.get(k)]
        for w in work:
            if not os.path.exists(w):
                scan.add("scan", UNM, "missing " + w)
        if not work:
            scan.add("scan", LOOK, "no work files listed, so a paste can't be detected here")
        else:
            files, hits, looks, unread = scan_work(work, refs, skip)
            if not refs:
                scan.add("scan", UNM, "no reference could be read")
            if hits:
                scan.add("scan", FAIL, "; ".join(hits[:3]))
            if looks or unread:
                scan.add("scan", LOOK, "; ".join(looks[:3]) + (" %d unreadable" % unread if unread else ""))
            if not hits and not looks and not unread:
                scan.add("scan", OK, "%d files, no reference bytes, base64, data URI or crop" % files)
    except Stop:
        pass
    except Exception as e:
        scan.rows.append(("error", UNM, "%s: %s" % (type(e).__name__, e)))
    for t in tables:
        show("== %s %s" % (t.sid, t.tag()))
        for name, status, text in t.rows:
            show("%-8s%-11s%s" % (name, status, text))
    boards = [t.board for t in tables if t.board]
    show("OPEN BY EYE:" if boards else "NO BOARDS BUILT")
    for b in boards:
        print(b)
    show("Not a verdict. The Teacher still opens every board and grades what the picture can't show.")
    tags = [t.tag() for t in tables]
    return EXIT[UNM] if UNM in tags else EXIT[FAIL] if FAIL in tags else NEEDS_EYES


if __name__ == "__main__":
    try:
        result = main()
    except SystemExit as e:  # argparse exits 2 on bad arguments, which must not read as a fail; -h exits 0 and grades nothing
        result = 3 if e.code else 0
    except Exception as e:  # any error is UNMEASURED
        print("UNMEASURED: %s" % scrub("%s: %s" % (type(e).__name__, e)))
        result = 3
    sys.exit(result)
```
