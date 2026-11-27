# REPORT — sleds_r3 pilot 2: Sled 9 Santa's Sleigh

## Result

Best preserved build: **round 3** in `models/sleds_r3.blend` and
`models/Sled_Sleigh.fbx`. The top silhouette gate passes; the complete model does
not pass the task gate because the side/front silhouettes remain too full and the
QA budget/degenerate-face checks fail. The held-out hero is shown in
`codex_work/sleigh_compare.png` and `review/sleigh_hero.png`.

Build references used: `refs/views/Sleigh_side.png`, `Sleigh_top.png`,
`Sleigh_front.png`, and `Sleigh_back.png`. The supplied hero crop was held out.
No old flipped crops were used and no re-crop was needed.

| model | tris | IoU side | IoU top | IoU front | IoU back | aspect max | details ticked | status |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Sled_Sleigh | 2,492 | 0.5878 | 0.8712 | 0.6199 | 0.7165 | 0.0664 | S body ✓; gold curled trim ✓; curled runners ✓; 3 under-body scrolls/side ✓; red seat/back cushion ✓; front gold roll/end curls ✓ | **FAIL** |

IoU method: `bl_compare`, `fit="height"`, against the four supplied 1024 px
orthographic views. Gate renders are in `codex_work/pilot2_gate_r3/`; the
per-view diff outputs are in `codex_work/` with the `pilot2_*_r3` prefix.

Measured aspect conflict from the references: side L/H = 1.784, top W/L = 0.525,
front W/H = 0.878, back W/H = 0.891. The build follows the side+top anchors as
requested; the resulting front/back width mismatch remains about 6–7%.

`bl_qa.gates` result: FAIL — 2,492 > 2,000 tris; `Sled_Sleigh_gold` has 2
degenerate faces and 84 non-manifold edges. The FBX is exported with selected
mesh objects, FBX scale applied, Forward -Z, Up Y. No upload was performed.

## Outputs

- [recipe](../recipes/sleigh_pilot2.py)
- [blend](../models/sleds_r3.blend)
- [FBX](../models/Sled_Sleigh.fbx)
- [compare sheet](sleigh_compare.png)
- [review hero](../review/sleigh_hero.png)
- [review turntable](../review/sleigh_turntable.png)
- [metrics](sleigh_metrics.json)
- [QA](sleigh_qa.json)

The next repair should replace the merged gold ribbon/arc construction with
fewer welded sweep paths and remove the remaining accidental central vertical
member visible in front/back, then rerun the four-view gate before export.
