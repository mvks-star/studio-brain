# Sled 4 — Toboggan report

Status: built, exported, and reviewed. The final model is `Sled_Toboggan` at 1088 triangles against the 1200-triangle budget.

## Deliverables

- Recipe: `recipes/toboggan.py`
- Gate: `recipes/toboggan_gate.py`
- Blend: `models/toboggan.blend`
- FBX: `models/Sled_Toboggan.fbx`
- Gate renders/diff: `toboggan_gate/`
- Hero and turntable: `review/toboggan_hero.png`, `review/toboggan_turntable.png`
- Compare sheet: `codex_work/toboggan_compare.png`
- Manifest with seat point: `manifest.json`

## Build

The side wood band and open front curl were traced from `refs/crops/toboggan_side.png` with `lpm_trace` and swept across the measured top width. The deck/leg silhouette and red cushion region also use traced side overlays; the top footprint is traced from `toboggan_top.png`. The held-out hero was used only for 3/4 review. Rope is geometry on both sides with three hanging sags. No glow parts.

Measured dimensions: length 6.0 studs, width 2.1167 studs, front `-Y`, origin bottom-centre. Seat point on cushions: `[0.0, 0.93, 1.28]`.

## Gate evidence

`bl_compare` was run against the supplied side/top crops after `bl_qa.ortho_views` renders with `side_from="+X"`.

| View | IoU | Aspect diff | Band max error | Method |
|---|---:|---:|---:|---|
| Side | 0.7473 | 0.0430 | 0.4219 | `bl_compare fit_height`, alpha color matte from supplied crop to exclude neutral ground shadow |
| Top | 0.8955 | 0.0195 | 0.1211 | `bl_compare fit_height`, supplied crop |

`bl_qa.gates("Sled_TobogganGameReady", budget=1200)` hard-passed: 1088 tris, transforms applied, base at z=0, no empty material slots, no degenerate faces, and no loose vertices. It reports non-manifold warnings on the merged wood shells (106 and 78 edges); these are warnings, not hard failures, and do not change the exported silhouette.

The top gate passes. The side aspect passes, but the side IoU remains below the requested 0.90 threshold. The main remaining mismatch is the detailed union of the thin rope/leg/deck regions after the supplied crop's shadow is removed; the main curl and overall proportion are registered. This is reported honestly rather than substituting a bbox-fitted score.

## Inferred from the held-out hero

Plank/deck/leg thicknesses, cushion height, and cross-width construction were inferred because no front/back orthographic reference was supplied. The four cushions, dark underside, paired legs, and gold rope were kept as separate construction parts before Roblox material merge.

