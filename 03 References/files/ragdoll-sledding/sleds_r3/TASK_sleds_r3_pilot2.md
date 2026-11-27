# TASK — PILOT 2: Sled 9 Santa's Sleigh, route A+, with per-view references

Read `TASK_sleds_r3.md` (method, sizes, gates, delivery, report) and BLENDER_BASE rule 16 (crops).
Pilot 1 failed because its crops were UPSIDE DOWN (bpy row loop). Old crops: `refs/crops/flipped_by_codex/` — do not use.
Start the recipe from scratch (you may reuse helper code from `recipes/sleigh.py`, not its shapes or numbers).

## References (do NOT re-crop; look at them first)
Build views (1024 px, Gemini, made from the owner's sheet):
- `refs/views/Sleigh_side.png` — side, **front of the sleigh on the RIGHT** (big gold runner curl + low body curl on the
  right = front; tall seat-back curl on the left = back).
- `refs/views/Sleigh_top.png` — top, **front at the TOP** (runner curls at the top).
- `refs/views/Sleigh_front.png` — front: gold scroll roll across the front, red front panel, runner curls.
- `refs/views/Sleigh_back.png` — back: tall red back panel, gold side scrolls, runner cross bars.
Held-out (never build from it): `refs/crops/sleigh_hero.png` (owner's sheet, correct orientation).
Small sheet crops for colour only: `refs/crops/sleigh_side.png`, `refs/crops/sleigh_top.png`.

Measured by the lead (silhouette bbox, px): side L/H = 1.786; top W/L = 0.525; front W/H = 0.875; back W/H = 0.891.
Cross-check: top+front predict side L/H = 1.665-1.696 (5-7 % off side) — build to the side + top numbers, report the
front/back mismatch. The owner's small sheet is ~10 % longer/wider (L/H 2.0, W/L 0.58): record it, follow the views.

## Build
- Length 7.5 studs (front runner curl tip to back), other sizes from the ratios above.
- The red body side is ONE `sweep` of the traced S outline (trace it from the side view mask, 30-60 points), two side
  panels + floor + front panel + tall back panel; gold trim = concave-safe `sweep` ribbons following the body outline;
  runner = `sweep` outline with the front curl traced from the side view; scroll loops under the body = `kit.handle_arc`
  chains (3 per side as in the side view); front gold roll = `prism`/`lathe` cylinder with curled ends; seat cushion +
  back cushion = boxes/grid_box with bend.
- Gate renders: `bl_qa.ortho_views(..., side_from="+X" or "-X")` so the front is on the RIGHT like the reference —
  check the first render orientation against the reference before scoring.

## Gates
side IoU >= 0.85, top >= 0.85, front >= 0.80, aspect <= 5 % vs the views; `bl_qa.gates` PASS; held-out hero
side-by-side. Max 3 rounds, one cause per round. Keep the best measured version.

## Output
Same as pilot 1 (models/Sled_Sleigh.fbx, models/sleds_r3.blend, review/, codex_work/sleigh_compare.png with
hero ref | our hero | side ref | our side | top ref | our top | front ref | our front), report
`codex_work/REPORT_sleds_r3_pilot2.md`, `LESSONS_sleds_r3_pilot2.md`, `SKILL_UPGRADES_sleds_r3_pilot2.md`.
