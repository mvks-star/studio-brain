---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/cv2_stub/cv2.py"
lines: 8
---
> Код из `rstudio-skills/roblox-animation/scripts/cv2_stub/cv2.py` (2026-12-06, 62ff3a5, 8 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```python
# stub: Blender's Python has numpy but no OpenCV; the metrics do not need drawing
import numpy as _np
FONT_HERSHEY_SIMPLEX = 0; LINE_AA = 16
def _noop(*a, **k): return None
fillConvexPoly = polylines = circle = putText = line = rectangle = _noop
def convexHull(p): return p
def imencode(ext, img): return True, _np.zeros(1, _np.uint8)
```
