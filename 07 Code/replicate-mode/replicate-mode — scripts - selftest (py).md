---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/selftest.py"
lines: 86
---
> Код из `rstudio-skills/replicate-mode/scripts/selftest.py` (2026-12-06, 62ff3a5, 86 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```python
"""selftest.py: checks this skill works on this PC, end to end on synthetic images. py -X utf8 -I selftest.py
Checks Python 3.11+, numpy, Pillow, opencv-python and ffmpeg; then qualifies a gate on a generated picture, checks that the
picture itself passes and a broken copy fails, freezes and checks identity rules, compares motion, and runs fit.py on a
two-number renderer. Exit 0 = SELFTEST PASS."""
import importlib, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PY = [sys.executable, "-X", "utf8", "-I"]
bad = []
def say(ok, what):
    print(("OK    " if ok else "FAIL  ") + what)
    if not ok:
        bad.append(what)
def run(args, cwd):
    p = subprocess.run(PY + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    return p.returncode, (p.stdout + p.stderr).strip()
RENDER = '''import json, os
from PIL import Image, ImageDraw
def draw(r, x):
    im = Image.new("RGB", (192, 192), (30, 34, 48))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 172, 60], fill=(240, 196, 60))
    d.ellipse([x - r, 110 - r, x + r, 110 + r], fill=(90, 200, 120))
    d.rectangle([120, 130, 170, 170], fill=(200, 80, 80))
    return im
def fit_render(values, out_dir):
    draw(int(round(values["r"])), int(round(values["x"]))).save(os.path.join(out_dir, "s.png"))
'''
def main():
    say(sys.version_info >= (3, 11), "Python %d.%d (needs 3.11+)" % sys.version_info[:2])
    for mod, pkg in (("numpy", "numpy"), ("PIL", "Pillow"), ("cv2", "opencv-python")):
        try:
            importlib.import_module(mod)
            say(True, pkg)
        except ImportError:
            say(False, "%s missing (see references/setup.md)" % pkg)
    say(shutil.which("ffmpeg") is not None, "ffmpeg on PATH (needed for video and h264 captures)")
    if any("missing" in b for b in bad):
        print("SELFTEST FAIL")
        return 1
    d = tempfile.mkdtemp(prefix="rm_selftest_")
    try:
        with open(os.path.join(d, "render.py"), "w", encoding="utf-8") as f:
            f.write(RENDER)
        sys.path.insert(0, d)
        import render
        render.draw(24, 60).save(os.path.join(d, "ref.png"))
        render.draw(24, 61).save(os.path.join(d, "held.png"))
        render.draw(0, 60).save(os.path.join(d, "broken.png"))
        render.draw(16, 48).save(os.path.join(d, "start.png"))
        gate = [os.path.join(HERE, "replicate_gate.py")]
        code, out = run(gate + ["qualify", "--ref", "ref.png", "--heldout", "held.png", "--out", "gate"], d)
        say(code == 0 and '"gate_rows"' in out, "qualify freezes a gate")
        code, out = run(gate + ["check", "--gate", "gate", "--cand", "ref.png", "--label", "SELF", "--out", "out"], d)
        say(code == 0, "the reference itself passes its gate")
        code, out = run(gate + ["check", "--gate", "gate", "--cand", "broken.png", "--label", "BROKEN", "--out", "out"], d)
        say(code == 2, "a copy with a missing element fails")
        json.dump({"checks": [{"name": "green_share", "kind": "share", "where": {"colour": [90, 200, 120], "within": 20}, "ref": "ref.png", "tol": 0.01}]},
                  open(os.path.join(d, "identity.json"), "w"))
        code, _ = run([os.path.join(HERE, "identity.py"), "freeze", "--spec", "identity.json", "--out", "lock.json"], d)
        c1, _ = run([os.path.join(HERE, "identity.py"), "check", "--lock", "lock.json", "--cand", "ref.png"], d)
        c2, _ = run([os.path.join(HERE, "identity.py"), "check", "--lock", "lock.json", "--cand", "broken.png"], d)
        say(code == 0 and c1 == 0 and c2 == 2, "identity checks freeze, pass the reference, fail the broken copy")
        for name, shift in (("mref", 0), ("mcand", 0), ("mlate", 3)):
            os.makedirs(os.path.join(d, name))
            for i in range(48):
                t = i - shift
                x = 40 + (min(max(t - 10, 0), 12) * 5 if t < 30 else max(60 - (t - 30) * 5, 0))
                render.draw(20, x).save(os.path.join(d, name, "%03d.png" % i))
        c1, _ = run([os.path.join(HERE, "motion.py"), "compare", "--ref", "mref", "--cand", "mcand"], d)
        c2, _ = run([os.path.join(HERE, "motion.py"), "compare", "--ref", "mref", "--cand", "mlate"], d)
        say(c1 == 0 and c2 == 2, "motion gate passes the same timing, fails 3 frames late")
        json.dump({"render_module": "render.py", "states": {"s": "gate"},
                   "params": [{"name": "r", "value": 16, "min": 4, "max": 40, "step": 4, "integer": True},
                              {"name": "x", "value": 48, "min": 30, "max": 90, "step": 6, "integer": True}]},
                  open(os.path.join(d, "PARAMS.json"), "w"))
        code, out = run([os.path.join(HERE, "fit.py"), "PARAMS.json", "--out", "fitout", "--budget", "80"], d)
        vals = {p["name"]: p["value"] for p in json.load(open(os.path.join(d, "PARAMS.json")))["params"]}
        say(code == 0 and vals == {"r": 24, "x": 60}, "fit.py finds the numbers with no model calls (%s)" % vals)
    finally:
        sys.path.pop(0) if sys.path and sys.path[0] == d else None
        shutil.rmtree(d, ignore_errors=True)
    print("SELFTEST PASS" if not bad else "SELFTEST FAIL: %d problems" % len(bad))
    return 1 if bad else 0
if __name__ == "__main__":
    sys.exit(main())
```
