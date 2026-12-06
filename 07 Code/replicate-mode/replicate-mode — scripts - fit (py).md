---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/fit.py"
lines: 376
---
> Код из `rstudio-skills/replicate-mode/scripts/fit.py` (2026-12-06, 62ff3a5, 376 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```python
"""fit.py: tunes numbers against the frozen replicate gate with no model calls. Lives next to replicate_gate.py.

  fit.py PARAMS.json --out DIR [--budget 300] [--halvings 3] [--timeout 300] [--log FILE]

PARAMS.json:
  {"render": ["{python}", "render.py", "{values}", "{out}"],      list form, run from the folder holding PARAMS.json
   "states": {"panel": "gate_dir"},                               state name -> a gate made by replicate_gate.py qualify
   "params": [{"name": "pitch", "value": 7, "min": 3, "max": 12, "step": 1},
              {"name": "w1", "value": 2, "min": 1, "max": 9, "step": 1, "group": "ink", "integer": true}]}

The render command reads {values} (a JSON file of {name: value}) and writes {out}/<state>.png for every state, at the reference size.
Faster: give "render_module": "render.py" instead of "render". fit.py imports it once and calls its fit_render(values, out_dir)
for each render, in the job folder, which skips a Python start per render (about 0.35 s of a roughly 1.15 s render plus check).
Parameters sharing a group move together, each by its own step. "integer": true keeps a parameter whole.

Search: coordinate descent. A coordinate that improves keeps going the same way; a pass with no move halves every step.
The walker may cross states the keep rule forbids; those are never kept. A quarter of the budget is held back to repair its regressions.
Objective: fewest failing gate rows, then lowest total excess (sum of deviation / tolerance - 1 over the failing rows).
Keep rule: a state is accepted only if no row that passed now fails, under the gate's own rule, so the passing set only grows.
The gate files are read, never written. check's history is not touched, so run check once on the result afterwards.

The first render is repeated and the best values are rendered once more at the end; both must measure the same.
PARAMS.json is written only after that, and only if the result improved. --out receives <state>.png for the verified values.

Exit codes: 0 every gate row passes, 2 rows still fail, 3 error (nothing claimed, PARAMS.json untouched, no captures in --out).
"""
import argparse, contextlib, hashlib, importlib.util, io, json, math, os, shutil, subprocess, sys, tempfile, time

import numpy as np


class FitError(Exception):
    pass


def load_tool():
    path = os.environ.get("REPLICATE_GATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "replicate_gate.py")
    spec = importlib.util.spec_from_file_location("replicate_gate", path)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool


def gate_call(fn, *args):
    """The gate tool exits on bad input. Here that is an error to report, with its message kept out of stdout."""
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            return fn(*args)
    except SystemExit:
        raise FitError(said.getvalue().strip() or "the gate tool refused")


def seal(folder):
    out = {}
    for root, _, names in os.walk(folder):
        for n in names:
            p = os.path.join(root, n)
            with open(p, "rb") as f:
                out[os.path.relpath(p, folder)] = hashlib.sha256(f.read()).hexdigest()
    return out


class Measured:
    def __init__(self, img, fails, excess):
        self.img, self.fails, self.excess = img, fails, excess


class State:
    def __init__(self, tool, name, gate_dir):
        self.tool, self.name, self.dir = tool, name, gate_dir
        self.g = gate_call(tool.read_gate, gate_dir)
        self.model = self.g.get("capture", "none")
        self.regions = gate_call(tool.regions_of, self.g)
        self.meter = tool.Meter(gate_call(tool.load, self.g["ref"]), self.regions, clip_cuts=tool.lossy_of(self.model) != "none")  # the cuts check uses
        self.tol = {r: self.g["rows"][r]["tol"] for r in self.g["gate_rows"]}
        self.sealed = seal(gate_dir)

    def measure(self, path, prev=None):
        img = gate_call(self.tool.load_cand, path, self.g)
        if prev is not None and np.array_equal(img, prev.img):
            return prev
        res = self.meter.measure(gate_call(self.tool.capture, img, self.model))
        fails, excess = set(), 0.0
        for r, t in self.tol.items():
            d = float(self.tool.dev(res[r]))
            if d > t:
                fails.add(r)
                excess += d / t - 1
        return Measured(img, fails, excess)

    def new_fails(self, new, old):
        """The gate's keep rule: rows that passed and now fail, less capture noise out of reach of every changed pixel."""
        rows = sorted(new.fails - old.fails)
        reach = self.tool.noise_reach((old.img != new.img).any(axis=2), self.regions, self.model)
        return self.tool.split_noise(rows, reach)[0] if reach is not None else rows

    def recheck(self):
        gate_call(self.tool.read_gate, self.dir)
        if seal(self.dir) != self.sealed:
            raise FitError("files in gate %s changed during the fit" % self.name)


def validate(cfg):
    cmd, states, params = cfg.get("render"), cfg.get("states"), cfg.get("params")
    if "render_module" in cfg:
        if cmd is not None or not isinstance(cfg["render_module"], str) or not cfg["render_module"].endswith(".py"):
            raise FitError("render_module must be a .py file name, given instead of render")
    elif not (isinstance(cmd, list) and cmd and all(isinstance(x, str) for x in cmd)):
        raise FitError("render must be a list of strings")
    elif not any("{values}" in x for x in cmd) or not any("{out}" in x for x in cmd):
        raise FitError("render must use {values} and {out}")
    if not (isinstance(states, dict) and states):
        raise FitError("states must name at least one gate")
    if not (isinstance(params, list) and params):
        raise FitError("params must not be empty")
    seen = set()
    for p in params:
        n = p.get("name")
        if not isinstance(n, str) or n in seen:
            raise FitError("every parameter needs a unique name, got %r" % (n,))
        seen.add(n)
        for k in ("value", "min", "max", "step"):
            v = p.get(k)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                raise FitError("%s.%s must be a finite number" % (n, k))
        if not p["min"] <= p["value"] <= p["max"] or p["step"] <= 0:
            raise FitError("%s needs min <= value <= max and step > 0" % n)
        if p.get("integer") and not all(float(p[k]).is_integer() for k in ("value", "min", "max", "step")):
            raise FitError("%s is integer, so value, min, max and step must be whole" % n)


def blocks_of(params):
    out, where = [], {}
    for p in params:
        g = p.get("group")
        if g is None:
            out.append([p["name"]])
        elif g in where:
            where[g].append(p["name"])
        else:
            where[g] = [p["name"]]
            out.append(where[g])
    return out


def moved(block, values, spec, scale, sign):
    """The values after moving this block, or None if it can't move at this step size."""
    deltas = {}
    for n in block:
        d = scale * spec[n]["step"]
        if spec[n].get("integer"):
            d = round(d)
            if d == 0:
                return None
        deltas[n] = sign * d
    t = 1.0
    for n in block:
        room = (spec[n]["max"] if sign > 0 else spec[n]["min"]) - values[n]
        t = min(t, room / deltas[n])
    if t <= 1e-12:
        return None
    out = dict(values)
    for n in block:
        v = values[n] + t * deltas[n]
        out[n] = int(round(v)) if spec[n].get("integer") else round(v, 6)
    return out if out != values else None


def score(ms):
    return sum(len(m.fails) for m in ms.values()), sum(m.excess for m in ms.values())


def better(a, b):
    """Lexicographic, with the last field (total excess) needing a real drop."""
    return a[:-1] < b[:-1] or (a[:-1] == b[:-1] and a[-1] < b[-1] - 1e-6)


class Fit:
    def __init__(self, a):
        self.a = a
        self.path = os.path.abspath(a.params)
        self.home = os.path.dirname(self.path)
        with open(self.path, encoding="utf-8-sig") as f:
            self.cfg = json.load(f)
        validate(self.cfg)
        self.spec = {p["name"]: p for p in self.cfg["params"]}
        self.out = os.path.abspath(a.out)
        self.renders, self.t0, self.log_file, self.tmp = 0, time.time(), None, None
        self.states = {}

    def open(self, tool):
        for n, d in self.cfg["states"].items():
            d = os.path.abspath(os.path.join(self.home, d))
            if os.path.normcase(self.out + os.sep).startswith(os.path.normcase(d + os.sep)):
                raise FitError("--out is inside gate %s; gate folders are read-only" % n)
            self.states[n] = State(tool, n, d)

    def log(self, **kw):
        if self.log_file:
            self.log_file.write(json.dumps(kw, ensure_ascii=False, separators=(",", ":")) + "\n")
            self.log_file.flush()

    def render(self, values, prev=None):
        self.renders += 1
        out = os.path.join(self.tmp, "r%d" % self.renders)  # a new empty folder, so a render that writes nothing can't pass off an old capture
        os.makedirs(out)
        if "render_module" in self.cfg:
            self.render_in_process(dict(values), out)
        else:
            vf = os.path.join(self.tmp, "values.json")
            with open(vf, "w", encoding="utf-8") as f:
                json.dump(values, f)
            cmd = [x.replace("{values}", vf).replace("{out}", out).replace("{python}", sys.executable) for x in self.cfg["render"]]
            try:
                p = subprocess.run(cmd, cwd=self.home, capture_output=True, timeout=self.a.timeout)
            except subprocess.TimeoutExpired:
                raise FitError("render timed out after %s s" % self.a.timeout)
            if p.returncode:
                raise FitError("render exited %d: %s" % (p.returncode, p.stderr.decode("utf-8", "replace")[-300:].strip()))
        ms = {}
        for n, s in self.states.items():
            f = os.path.join(out, n + ".png")
            if not os.path.isfile(f):
                raise FitError("render wrote no capture for state %s" % n)
            ms[n] = s.measure(f, prev[n] if prev else None)
        shutil.rmtree(os.path.join(self.tmp, "r%d" % (self.renders - 1)), ignore_errors=True)
        self.last_dir = out
        return ms

    def render_in_process(self, values, out):
        """render_module: the job's file is imported once and its fit_render(values, out_dir) called per render, saving a
        Python start and the imports each time (about 0.35 s). It runs from the job folder; the repeat check still catches leaked state."""
        if not hasattr(self, "fn"):
            path = os.path.join(self.home, self.cfg["render_module"])
            sys.path.insert(0, self.home)
            spec = importlib.util.spec_from_file_location("fit_render_module", path)
            mod = importlib.util.module_from_spec(spec)
            with contextlib.chdir(self.home):
                spec.loader.exec_module(mod)
            self.fn = getattr(mod, "fit_render", None)
            if not callable(self.fn):
                raise FitError("%s has no fit_render(values, out_dir)" % self.cfg["render_module"])
        try:
            with contextlib.chdir(self.home), contextlib.redirect_stdout(io.StringIO()):
                self.fn(values, out)
        except Exception as e:  # the job's own code: any error is the render's failure, never a measurement
            raise FitError("render raised %s: %s" % (type(e).__name__, str(e)[-300:]))

    def regressions(self, ms, kept):
        return [r for n, st in self.states.items() for r in st.new_fails(ms[n], kept[n])]

    def descend(self, walk_v, walk, repair, limit):
        """Coordinate descent from walk_v. A walker may pass through states the keep rule forbids, but only a state that honours
        the keep rule against the last kept state is ever kept. In repair the walker first removes its regressions."""
        def key(ms):
            return (len(self.regressions(ms, self.kept)),) + score(ms) if repair else score(ms)
        blocks, scale, level = blocks_of(self.cfg["params"]), (0.5 if repair else 1.0), (1 if repair else 0)
        last = {i: 1 for i in range(len(blocks))}
        tried = {json.dumps(walk_v, sort_keys=True)}
        while level <= self.a.halvings:
            any_move = False
            for i, block in enumerate(blocks):
                for sign in (last[i], -last[i]):
                    went = False
                    while True:
                        if not score(self.kept)[0]:
                            return walk_v, walk, "all rows pass"
                        nv = moved(block, walk_v, self.spec, scale, sign)
                        if nv is None or json.dumps(nv, sort_keys=True) in tried:
                            break
                        if self.renders >= limit:
                            return walk_v, walk, "budget"
                        tried.add(json.dumps(nv, sort_keys=True))
                        ms = self.render(nv, walk)
                        s, new = score(ms), self.regressions(ms, self.kept)
                        keep = not new and better(s, score(self.kept))
                        step = better(key(ms), key(walk))
                        self.log(n=self.renders, scale=scale, set={k: nv[k] for k in block}, fails=s[0], excess=round(s[1], 3), walk=step, kept=keep, new=new[:3], repair=repair)
                        if keep:
                            self.kept_v, self.kept = nv, ms
                        if not step:
                            break
                        walk_v, walk, went, any_move, last[i] = nv, ms, True, True, sign
                    if went:
                        break
            if not any_move:
                scale, level = scale / 2, level + 1
        return walk_v, walk, "all rows pass" if not score(self.kept)[0] else "steps exhausted"

    def search(self, values, best):
        limit = self.a.budget - 1  # the last render is held back for the verify
        self.kept_v, self.kept = values, best
        v, m, why = self.descend(values, best, False, self.renders + int(0.75 * (limit - self.renders)))  # a quarter is held back for repair
        if why == "budget" or (why != "all rows pass" and better(score(m), score(self.kept))):
            why = self.descend(v, m, True, limit)[2]
        return self.kept_v, self.kept, why

    def finish(self, values, best, start_values, first):
        check = self.render(values)
        if score(check)[0] != score(best)[0] or abs(score(check)[1] - score(best)[1]) > 1e-6 or any(check[n].fails != best[n].fails for n in best):
            raise FitError("the best values did not measure the same when rendered again")
        for s in self.states.values():
            s.recheck()
        os.makedirs(self.out, exist_ok=True)
        for n in self.states:
            shutil.copyfile(os.path.join(self.last_dir, n + ".png"), os.path.join(self.out, n + ".png"))
        improved = better(score(best), score(first))
        if improved:
            for p in self.cfg["params"]:
                p["value"] = values[p["name"]]
            tmp = self.path + ".fit_tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.cfg, f, indent=1, ensure_ascii=False)
            os.replace(tmp, self.path)
        return improved

    def run(self):
        os.makedirs(self.out, exist_ok=True)
        for n in self.cfg["states"]:  # a capture left by an earlier run must not look like this run's result
            p = os.path.join(self.out, n + ".png")
            if os.path.isfile(p):
                os.remove(p)
        log_path = os.path.abspath(self.a.log or os.path.join(self.out, "fit_log.jsonl"))
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        with open(log_path, "w", encoding="utf-8") as self.log_file, tempfile.TemporaryDirectory() as self.tmp:
            try:
                tool = load_tool()
                self.open(tool)
                gate_call(tool.idle)
                if self.a.budget < 3:
                    raise FitError("the budget must allow 3 renders: the first, its repeat and the verify")
                start = {p["name"]: p["value"] for p in self.cfg["params"]}
                first = self.render(start)
                again = self.render(start, first)
                if abs(score(first)[1] - score(again)[1]) > 1e-6 or any(first[n].fails != again[n].fails for n in first):
                    raise FitError("the render is not repeatable; fix seeds and remove timing from it")
                self.log(start=score(first)[0], excess=round(score(first)[1], 3), budget=self.a.budget, digests={n: s.g["digest"][:12] for n, s in self.states.items()})
                values, best, why = self.search(start, first)
                improved = self.finish(values, best, start, first)
            except FitError as e:
                self.log(error=str(e), renders=self.renders)
                print("fit: ERROR at render %d: %s" % (self.renders, e))
                print("fit: nothing claimed; %s is unchanged" % os.path.basename(self.path))
                return 3
            a, b = score(first), score(best)
            total = sum(len(s.tol) for s in self.states.values())
            changed = [k for k in start if start[k] != values[k]]
            secs = time.time() - self.t0
            self.log(end=why, fails=b[0], excess=round(b[1], 3), renders=self.renders, seconds=round(secs, 1), values=values)
        print("fit: failing gate rows %d -> %d of %d; excess %.1f -> %.1f" % (a[0], b[0], total, a[1], b[1]))
        print("fit: %d/%d renders, %.0f s, stopped: %s; %d of %d values moved" % (self.renders, self.a.budget, secs, why, len(changed), len(start)))
        print("fit: %s; captures in %s; log %s" % ("best values written to " + os.path.basename(self.path) if improved else "no improvement, params unchanged", self.out, log_path))
        return 0 if not b[0] else 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("params")
    ap.add_argument("--out", required=True)
    ap.add_argument("--budget", type=int, default=300)
    ap.add_argument("--halvings", type=int, default=3)
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("--log")
    a = ap.parse_args()
    try:
        return Fit(a).run()
    except (FitError, ValueError, TypeError, KeyError, IndexError, AttributeError, OSError, ImportError, SyntaxError) as e:
        print("fit: ERROR: %s: %s" % (type(e).__name__, e))
        print("fit: nothing claimed; params unchanged")
        return 3


if __name__ == "__main__":
    sys.exit(main())
```
