---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/rows_rim.py"
lines: 131
---
> Код из `rstudio-skills/replicate-mode/scripts/rows_rim.py` (2026-12-06, 62ff3a5, 131 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```python
"""rows_rim.py: one-pixel detail rows for replicate_gate.py, for rendered or bevelled art (raised glyphs, braille, chamfered plates).
The core rows are tuned to survive 2 px shifts, JPEG and resampling, so a missing 1 px side face, a 3-5 px corner nub or a lumpy small
disc can pass all of them (the restroom sign job, 2026-11-09). These rows align the candidate first, then look at full resolution.

  rim.<region>.faces    share of the reference's side-face pixels (between the region's two tone classes, touching both) that are still
                        side-face pixels in the candidate
  rim.<region>.outline  worst boundary distance, both ways, between the candidate's and the reference's shape masks, specks under
                        4 px dropped (px, capped 8)

JPEG, blur, resampling and half-pixel moves destroy exactly this detail, so they are negatives for these rows, not positives (SKIP below):
the same exception the core detail rows have for blur. Use these rows only where the work is pixel-exact by design: a lossless reference
and a capture of none. Add with qualify --rows <this file>.
Module contract: MATCHING, FLOOR, SKIP, Rows(meter) with .measure(a), negatives(ref, regions).
"""
import cv2
import numpy as np

FLOOR = {"rim.faces": 0.02, "rim.outline": 1.0}
MATCHING = {"rim": ["rim_flat", "rim_nub", "blur3"]}
SKIP = {"rim": ("blur1.2", "resample0.75", "resample0.5", "halfpixel", "jpeg70")}
ALIGN, CAP, SPECK, MIN_FACES = 3, 8.0, 4, 3


def luma(a):
    a = a.astype(np.float64)
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def otsu(v):
    return float(cv2.threshold(np.clip(np.rint(v), 0, 255).astype(np.uint8).reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0])


def boundary(m):
    return m & ~cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)


def despeck(m):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= SPECK
    return keep[lab]


class Rows:
    def __init__(self, meter):
        self.ref, self.regions = meter.ref, meter.regions
        self.L = luma(self.ref)
        self.tone = {}
        for n, m in self.regions.items():
            v = self.L[m]
            t = otsu(v)
            lo, hi = v[v <= t], v[v > t]
            dark, lit = (float(np.median(lo)), float(np.median(hi))) if lo.size and hi.size else (t, t)
            self.tone[n] = ((dark + lit) / 2, dark, lit)  # halfway, never on a fill: Otsu can land on a second shade of one fill
        self.face = {n: self.faces(self.L, n) & m for n, m in self.regions.items()}
        thin = getattr(meter, "thin", set())  # the gate's rows that may be read but never gate
        for n, m in self.regions.items():
            t, dark, lit = self.tone[n]
            d, v = lit - dark, self.L[m]
            if d < 24 or float(((v > dark + 0.25 * d) & (v < lit - 0.25 * d)).mean()) > 0.05:  # no two tones, or the cut runs through a fill
                thin.update(("rim.%s.faces" % n, "rim.%s.outline" % n))
            if int(self.face[n].sum()) < MIN_FACES:
                thin.add("rim.%s.faces" % n)
        self.shape = {n: despeck(self.L > self.tone[n][0]) for n in self.regions}
        self.dt = {n: cv2.distanceTransform((~boundary(s)).astype(np.uint8), cv2.DIST_L2, 3) for n, s in self.shape.items()}

    def faces(self, L, n):
        """Pixels a quarter of the way or more in from both tone classes, with a pixel of each class in their 3x3: a one-pixel side face."""
        t, dark, lit = self.tone[n]
        d = lit - dark
        if d < 24:
            return np.zeros(L.shape, bool)
        k = np.ones((3, 3), np.uint8)
        near_dark = cv2.dilate((L <= dark + 0.25 * d).astype(np.uint8), k).astype(bool)
        near_lit = cv2.dilate((L >= lit - 0.25 * d).astype(np.uint8), k).astype(bool)
        return (L > dark + 0.25 * d) & (L < lit - 0.25 * d) & near_dark & near_lit

    def align(self, L):
        """Integer shift (within ALIGN px) that best matches the reference, so these rows judge detail, not placement: the core rows judge that."""
        best, arg = None, (0, 0)
        c = slice(ALIGN, -ALIGN)
        for dy in range(-ALIGN, ALIGN + 1):
            for dx in range(-ALIGN, ALIGN + 1):
                e = float(np.abs(np.roll(L, (dy, dx), axis=(0, 1))[c, c] - self.L[c, c]).mean())
                if best is None or e < best - 1e-9:
                    best, arg = e, (dy, dx)
        return np.roll(L, arg, axis=(0, 1))

    def measure(self, a):
        L = self.align(luma(a))
        out = {}
        for n, m in self.regions.items():
            f = self.face[n]
            base = int(f.sum())
            out["rim.%s.faces" % n] = (float((self.faces(L, n) & f).sum()) / max(base, 1), 1.0, "rim.faces", 1.01 / max(base, 1))
            s = despeck(L > self.tone[n][0])
            b, br = boundary(s) & m, boundary(self.shape[n]) & m
            dt = cv2.distanceTransform((~boundary(s)).astype(np.uint8), cv2.DIST_L2, 3)
            far = max(float(self.dt[n][b].max()) if b.any() else 0.0, float(dt[br].max()) if br.any() else 0.0)
            out["rim.%s.outline" % n] = (min(far, CAP), 0.0, "rim.outline")
        return out


def negatives(ref, regions):
    L = luma(ref)
    k = np.ones((3, 3), np.uint8)
    hi, lo = cv2.dilate(ref, k), cv2.erode(ref, k)
    Lhi, Llo = cv2.dilate(L, k), cv2.erode(L, k)
    flat, nub = ref.copy(), ref.copy()
    for m in regions.values():
        v = L[m]
        t = otsu(v)
        a, b = v[v <= t], v[v > t]
        if not (a.size and b.size):
            continue
        dark, lit = float(np.median(a)), float(np.median(b))
        d = lit - dark
        mid = (L > dark + 0.25 * d) & (L < lit - 0.25 * d) & m
        up = mid & ((Lhi - L) < (L - Llo))
        flat[up], flat[mid & ~up] = hi[up], lo[mid & ~up]  # each side face snapped to the nearer flat tone: outline kept, bevel lost
        s = despeck(L > (dark + lit) / 2) & m
        if not s.any():
            continue
        ys, xs = np.nonzero(boundary(s))
        i = int(np.argmax(xs - ys))  # the top-right-most boundary point
        y, x = int(ys[i]), int(xs[i])
        box = np.zeros(m.shape, bool)
        box[max(0, y - 4):y + 1, x:x + 5] = True
        nub[box & m] = np.median(ref[s], axis=0)  # a 4 px bump of the shape's own colour on its corner
    return {"rim_flat": flat, "rim_nub": nub}
```
