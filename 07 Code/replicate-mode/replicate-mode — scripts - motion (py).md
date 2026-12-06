---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/motion.py"
lines: 135
---
> Код из `rstudio-skills/replicate-mode/scripts/motion.py` (2026-12-06, 62ff3a5, 135 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```python
"""motion.py: the motion gate. Compares the timing of a candidate's motion with the reference's, frame by frame.

  compare --ref REF --cand CAND [--box x0,y0,x1,y1 | --boxes parts.json] [--out motion.json]
      REF and CAND are a video file or a folder of frames (sorted by name), at the same frame rate and size
      (two videos with different frame rates are UNMEASURED). --boxes takes {"name": [x0, y0, x1, y1]}, one per moving part.
      Prints, for each:
        activity   per-frame mean change (luma, 0-255) inside the box
        events     frames where motion starts and stops (the cut is fixed from the reference: halfway between its still and moving levels)
        period     the repeat length in frames, from autocorrelation; only with at least 1.5 cycles recorded, otherwise X
      and the verdict rows:
        events_count  same number of starts and stops
        events_shift  every start and stop within 1 frame of the reference's
        period        within 2% (or 1 frame, whichever is larger), when the reference has one
        curve         correlation of the two activity curves >= 0.9
      Exit 0 all pass, 2 any fail, 3 UNMEASURED (unreadable, different sizes, fewer than 3 frames, or no motion in the reference).
"""
import argparse, glob, json, os, sys

import cv2
import numpy as np

EVENT_SLACK, PERIOD_SHARE, MIN_CORR, MIN_CYCLES = 1, 0.02, 0.9, 1.5


def frames(path):
    """(grey frames, fps). A folder of frames has no fps (None)."""
    if os.path.isdir(path):
        files = sorted(f for f in glob.glob(os.path.join(path, "*")) if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp")))
        out = [cv2.imread(f, cv2.IMREAD_GRAYSCALE) for f in files]
        if any(f is None for f in out):
            raise ValueError("unreadable frame in %s" % path)
        return out, None
    cap, out = cv2.VideoCapture(path), []
    fps = cap.get(cv2.CAP_PROP_FPS) or None
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
    cap.release()
    if not out:
        raise ValueError("no frames read from %s" % path)
    return out, fps


def activity(fr, box):
    if box:
        x0, y0, x1, y1 = box
        fr = [f[y0:y1, x0:x1] for f in fr]
    return np.array([float(np.abs(b.astype(np.float64) - a).mean()) for a, b in zip(fr, fr[1:])])


def events(act, cut):
    on = act > cut
    edges = np.flatnonzero(np.diff(on.astype(int))) + 1
    return [(int(i), "start" if on[i] else "stop") for i in edges] + ([(0, "start")] if on[0] else [])


def period(act):
    """Repeat length in frames, or None. Needs MIN_CYCLES of it in the recording."""
    x = act - act.mean()
    if len(x) < 4 or not x.any():
        return None
    ac = np.correlate(x, x, "full")[len(x) - 1:] / (x ** 2).sum()
    for lag in range(2, len(x) // 2 + 1):  # the first local peak above 0.5 after the curve has dipped
        if ac[lag] > 0.5 and ac[lag] >= ac[lag - 1] and (lag + 1 >= len(ac) or ac[lag] >= ac[lag + 1]) and ac[1:lag].min() < 0.5:
            return lag if len(x) >= MIN_CYCLES * lag else None
    return None


def compare(a):
    (R, rfps), (C, cfps) = frames(a.ref), frames(a.cand)
    if len(R) < 3 or len(C) < 3:
        raise ValueError("need at least 3 frames each (ref %d, cand %d)" % (len(R), len(C)))
    if R[0].shape != C[0].shape:
        raise ValueError("ref frames are %s, cand frames %s; capture at the reference's size" % (R[0].shape[::-1], C[0].shape[::-1]))
    if rfps and cfps and abs(rfps - cfps) > 0.01 * rfps:  # frame counts would mean different times
        raise ValueError("ref is %.3f fps, cand %.3f fps; record at the reference's frame rate" % (rfps, cfps))
    if a.boxes:
        with open(a.boxes, encoding="utf-8") as f:
            parts = json.load(f)  # {"name": [x0, y0, x1, y1]}, one per moving part
    else:
        parts = {"": [int(v) for v in a.box.split(",")] if a.box else None}
    docs, ok = {}, True
    for name, box in parts.items():
        if name:
            print("== %s %s" % (name, box))
        good, docs[name or "all"] = compare_box(R, C, box, name)
        ok &= good
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(docs if a.boxes else docs["all"], f, indent=1)
    print("MOTION PASS" if ok else "MOTION FAIL")
    return 0 if ok else 2


def compare_box(R, C, box, name=""):
    ra, ca = activity(R, box), activity(C, box)
    still, moving = float(np.percentile(ra, 10)), float(np.percentile(ra, 90))
    if moving - still < 0.5:
        raise ValueError("the reference shows no motion in %s" % (name or "that box"))
    cut = (still + moving) / 2
    re_, ce = events(ra, cut), events(ca, cut)
    rp, cp = period(ra), period(ca)
    n = min(len(ra), len(ca))
    corr = float(np.corrcoef(ra[:n], ca[:n])[0, 1]) if n > 2 and ra[:n].std() and ca[:n].std() else 0.0
    rows = {"events_count": (len(re_) == len(ce) and [k for _, k in re_] == [k for _, k in ce], "%d vs %d" % (len(ce), len(re_)))}
    shifts = [abs(x - y) for (x, _), (y, _) in zip(ce, re_)] if rows["events_count"][0] else []
    rows["events_shift"] = (rows["events_count"][0] and max(shifts or [0]) <= EVENT_SLACK, "worst %s frames (slack %d)" % (max(shifts) if shifts else "-", EVENT_SLACK))
    if rp:
        rows["period"] = (cp is not None and abs(cp - rp) <= max(1, PERIOD_SHARE * rp), "%s vs %d frames" % (cp if cp else "none", rp))
    rows["curve"] = (corr >= MIN_CORR, "r = %.3f over %d frames" % (corr, n))
    doc = {"cut": round(cut, 4), "ref_events": re_, "cand_events": ce, "ref_period": rp if rp else "X (under %.1f cycles or none)" % MIN_CYCLES,
           "cand_period": cp, "rows": {k: {"pass": bool(v[0]), "detail": v[1]} for k, v in rows.items()}}
    for k, v in rows.items():
        print("%s %s: %s" % ("PASS" if v[0] else "FAIL", k, v[1]))
    print("ref period: %s" % doc["ref_period"])
    return all(v[0] for v in rows.values()), doc


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    c = s.add_parser("compare"); c.add_argument("--ref", required=True); c.add_argument("--cand", required=True); c.add_argument("--box"); c.add_argument("--boxes"); c.add_argument("--out")
    a = p.parse_args()
    try:
        return compare(a)
    except (ValueError, OSError, cv2.error) as e:  # a tool error is UNMEASURED, never a pass
        print("UNMEASURED: %s" % e)
        return 3


if __name__ == "__main__":
    sys.exit(main())
```
