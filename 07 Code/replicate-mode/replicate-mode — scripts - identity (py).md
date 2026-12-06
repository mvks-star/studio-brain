---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/identity.py"
lines: 163
---
> Код из `rstudio-skills/replicate-mode/scripts/identity.py` (2026-12-06, 62ff3a5, 163 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```python
"""identity.py: frozen identity checks, for the Matched-view lane (and any extra checks a Registered state needs).

  freeze --spec identity.json --out identity_lock.json   measures every target, prints them, and locks the spec, its reference
                                                          images and this tool by hash. Do this before the first build.
  check  --lock identity_lock.json --cand WORK.png [--cand ...]   PASS/FAIL per check. Exit 0 all pass, 2 any fail, 3 UNMEASURED
                                                          (the spec, a reference or this tool changed since freeze: freeze again and log why).

identity.json: {"checks": [{"name", "kind", "where", "target" | "ref", "tol"}]}
  where:  {"box": [x0, y0, x1, y1]?, "colour": [r, g, b]?, "within": 40?}  pixels in the box (default: whole image) whose colour is
          within `within` of `colour` (default: all of them). Boxes are in the image that is measured, so a Matched-view
          check gives the candidate's box in "cand_box" when it differs from the reference's.
  kind:   mean_colour  [r, g, b] of the selected pixels; tol is per channel
          share        selected pixels / box pixels
          count        components of the selected pixels, 4 px or more (tol 0 means exact)
          aspect       height / width of the largest component (angle-safe for a front view)
          extent       [w, h] of the largest component in px
          centroid     [x, y] of the largest component's centre, in image px (Registered extras: is it where it should be)
  target: a literal value, or "ref": "refs/front.png" to measure it on that reference image (paths relative to identity.json).
A tolerance is written once, before building; the lock is what stops it moving afterwards.
"""
import argparse, hashlib, json, os, sys

import cv2
import numpy as np
from PIL import Image

KINDS = ("mean_colour", "share", "count", "aspect", "extent", "centroid")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float64)


def select(a, where, box_key="box"):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = where.get(box_key) or where.get("box") or [0, 0, w, h]
    sub = a[max(0, y0):min(h, y1), max(0, x0):min(w, x1)]
    if sub.size == 0:
        raise ValueError("box %s is outside the %dx%d image" % ([x0, y0, x1, y1], w, h))
    at = (max(0, x0), max(0, y0))
    if "colour" in where:
        return sub, np.sqrt(((sub - np.array(where["colour"], np.float64)) ** 2).sum(axis=2)) <= where.get("within", 40), at
    return sub, np.ones(sub.shape[:2], bool), at


def largest(m):
    n, _, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    if n < 2:
        return None
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return st[i]


def measure(a, c, box_key="box"):
    sub, m, at = select(a, c["where"], box_key)
    k = c["kind"]
    if k == "centroid":
        n, _, st, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        if n < 2:
            return None
        i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        return [round(float(cen[i][0]) + at[0], 2), round(float(cen[i][1]) + at[1], 2)]
    if k == "mean_colour":
        return [round(float(v), 3) for v in sub[m].mean(axis=0)] if m.any() else None
    if k == "share":
        return round(float(m.mean()), 5)
    if k == "count":
        n, _, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        return int((st[1:, cv2.CC_STAT_AREA] >= 4).sum())
    s = largest(m)
    if s is None:
        return None
    if k == "aspect":
        return round(float(s[cv2.CC_STAT_HEIGHT]) / float(s[cv2.CC_STAT_WIDTH]), 5)
    return [int(s[cv2.CC_STAT_WIDTH]), int(s[cv2.CC_STAT_HEIGHT])]


def passes(value, target, tol):
    if value is None:
        return False
    v, t = np.atleast_1d(np.array(value, np.float64)), np.atleast_1d(np.array(target, np.float64))
    return v.shape == t.shape and bool(np.all(np.abs(v - t) <= tol + 1e-9))


def freeze(a):
    base = os.path.dirname(os.path.abspath(a.spec))
    with open(a.spec, encoding="utf-8-sig") as f:
        spec = json.load(f)
    checks, refs = [], {}
    for c in spec["checks"]:
        if c.get("kind") not in KINDS or "tol" not in c or "where" not in c or ("target" in c) == ("ref" in c):
            raise ValueError("check %r needs kind (%s), where, tol, and exactly one of target or ref" % (c.get("name"), "/".join(KINDS)))
        c = dict(c)
        if "ref" in c:
            p = os.path.join(base, c["ref"])
            refs[c["ref"]] = sha(p)
            c["target"] = measure(load(p), c)
            if c["target"] is None:
                raise ValueError("check %r selects nothing on %s" % (c["name"], c["ref"]))
        checks.append(c)
        print("%-30s target %s tol %s" % (c["name"], c["target"], c["tol"]))
    lock = {"spec": os.path.abspath(a.spec), "spec_sha256": sha(a.spec), "refs": refs, "tool_sha256": sha(os.path.abspath(__file__)), "checks": checks}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(lock, f, indent=1)
    print("locked %d checks -> %s" % (len(checks), a.out))
    return 0


def stale(lock):
    base = os.path.dirname(lock["spec"])
    if not os.path.isfile(lock["spec"]) or sha(lock["spec"]) != lock["spec_sha256"]:
        return "the spec changed since freeze"
    if sha(os.path.abspath(__file__)) != lock["tool_sha256"]:
        return "identity.py changed since freeze"
    for r, h in lock["refs"].items():
        p = os.path.join(base, r)
        if not os.path.isfile(p) or sha(p) != h:
            return "reference %s changed since freeze" % r
    return None


def check(a):
    with open(a.lock, encoding="utf-8") as f:
        lock = json.load(f)
    why = stale(lock)
    if why:
        print("UNMEASURED: %s; freeze again and log why" % why)
        return 3
    worst = 0
    for cand in a.cand:
        img = load(cand)
        bad = 0
        for c in lock["checks"]:
            v = measure(img, c, "cand_box")
            ok = passes(v, c["target"], c["tol"])
            bad += not ok
            print("%s %s | %s: %s, target %s +- %s" % ("PASS" if ok else "FAIL", os.path.basename(cand), c["name"], v, c["target"], c["tol"]))
        print("%s: %d/%d pass" % (os.path.basename(cand), len(lock["checks"]) - bad, len(lock["checks"])))
        worst = max(worst, 2 if bad else 0)
    return worst


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    f = s.add_parser("freeze"); f.add_argument("--spec", required=True); f.add_argument("--out", required=True)
    c = s.add_parser("check"); c.add_argument("--lock", required=True); c.add_argument("--cand", required=True, action="append")
    a = p.parse_args()
    try:
        return freeze(a) if a.cmd == "freeze" else check(a)
    except (ValueError, KeyError, OSError, json.JSONDecodeError, cv2.error) as e:  # a tool error is UNMEASURED, never a pass
        print("UNMEASURED: %s: %s" % (type(e).__name__, e))
        return 3


if __name__ == "__main__":
    sys.exit(main())
```
