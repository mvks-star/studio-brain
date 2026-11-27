# REPORT — sleds r3 pilot

## Sled 9 — Santa's Sleigh

| Sled | Tris | IoU side | IoU top | Aspect max | `bl_qa.gates` | Details | Notes |
|---|---:|---:|---:|---:|---|---|---|
| Sleigh | 1,716 / 2,000 | 0.5169 | 0.8426 | 0.043 | PASS | 5/5 | Strict IoU gate not passed; see below |

IoU method: `bl_compare` with `fit="height"`; side and top renders were made in Blender from the build camera. The side reference crop was cleaned only by removing a 22 px adjacent rocket fragment at the column boundary. Aspect tolerance passes (4.3%). The held-out 3/4 hero is shown in `codex_work/sleigh_compare.png` and rendered as `review/sleigh_hero.png`.

The pilot deliverables are complete, but this model is not a strict gate pass: side silhouette IoU is 0.3331 below the 0.85 requirement and top is 0.0074 below. `bl_qa.gates` passes budget, transforms, grounding, topology, loose-vertex and material checks.

## Required outputs

- `codex_work/AUDIT_sleigh.md` — written before the recipe.
- `recipes/sleigh.py` — rerunnable background Blender recipe using `lpm.py` and `lpm_kit.py`.
- `models/Sled_Sleigh.fbx` — selected mesh-only Roblox FBX, FBX scale, Forward -Z / Up Y.
- `models/sleds_r3.blend` — saved master with the finished `Sled_SleighGameReady` collection.
- `review/sleigh_hero.png` and `review/sleigh_turntable.png` — EEVEE owner review.
- `codex_work/sleigh_compare.png` — hero ref | our hero | side ref | our side | top ref | our top.
- `manifest.json` — materials, seat point, tris, IoU, aspect and signature details.

## Signature checklist

- [x] S-shaped red body side outline.
- [x] Gold curled scroll trim as geometry.
- [x] Gold runners with rising front curls.
- [x] Small scroll loops between body and runners.
- [x] Red seat and bent back.

## Iteration notes

1. Fixed Blender 5.3 EEVEE enum and reset ordering so comparison renders had valid lights/background.
2. Corrected measured overall proportions with Z ×1.68 and X ×1.15.
3. Lifted runner rails into body overlap to reduce an incorrect side wedge.
4. Replaced concave gold ribbon caps with independent sweep quads after the held-out hero exposed false filled gold panels.

