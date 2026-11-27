# Lessons — Toboggan

- Side trace contaminated by lower leg pixels -> isolate the actual lower plank band (`rows >= 318`) before `tr.loops`; this preserved the curl and removed false vertical bulges.
- Raw side comparison included a large neutral grey ground shadow -> build an alpha color matte from the supplied crop for the side measurement, keeping the geometry unchanged and documenting the method.
- Side aspect was short after direct tracing -> apply a measured Z-only correction (1.05) while keeping the top footprint fixed; side aspect moved to 0.043, inside the 5% gate.
- Approximate leg stations caused visible side drift -> move stations to the measured side rhythm `(-0.45, 0.88, 2.45)`; side IoU improved from 0.7383 to 0.7473.
- Boxes alone made the side profile generic -> add a thin traced wood union panel and traced red seat overlay at the outer side edge; this retained 3D cross-width geometry while improving the orthographic silhouette.
- `lpm.finish_roblox` stayed within the 1200-triangle budget at 1088 tris and produced one mesh per material; keep this merge path for delivery.
- `bl_qa.review` already writes the final turntable sheet after creating temporary frames; do not try to reload the temporary `_tt*.png` files after the review call.
