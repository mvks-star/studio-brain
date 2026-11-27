# TASK — Sled 4 Toboggan with the TRACED-OUTLINE method (route A+ v2)

The owner approved the method that built the Sleigh at side IoU 0.97. Use it exactly. Read first:
- `%USERPROFILE%\.claude\skills\blender-image-to-3d\references\modeling-craft.md` (the artist method + code map) — mandatory
- `%USERPROFILE%\.claude\skills\blender-image-to-3d\references\lpm-rules.md`, `roblox-lessons.md` (27.11 sections)
- **Worked example:** `recipes/sleigh_claude.py` + `recipes/sleigh_gate.py` in this folder. Copy its structure:
  `lpm_trace` masks → `tr.loops` (outer + holes) → `tr.simplify` → `tr.Fit` → `tr.sweep_x` panels; parameters at the top;
  `lpm.finish_roblox`; gate via `bl_qa.ortho_views` + `bl_compare`; review via `bl_qa.review`.
- Never type silhouette coordinates by eye. Trace them.

## References (prepared by the lead with ffmpeg, correct orientation, 4x upscaled from the owner's sheet; do not re-crop)
- `refs/crops/toboggan_side.png` — side view, **front (the big curl) on the LEFT** → `tr.Fit(..., flip_x=False)`, gate
  renders with `side_from="+X"` (check the first render: curl must be on the left).
- `refs/crops/toboggan_top.png` — top view, rotated so the **front is at the TOP** (square curl end top, rounded back bottom).
- `refs/crops/toboggan_hero.png` — 3/4 hero: HELD-OUT, only for the final side-by-side.
No front/back views: take the width from the top view; cross-sections from the hero by eye are allowed only for
thicknesses (plank, legs, cushion height), and say so in the report.

## What the toboggan is (from the hero)
- One wide wooden **plank** that runs along the ground and curls up and back at the front (full width, open curl you
  can see through from the side). In the side view this is the thin wooden band + curl → trace the wood mask of that
  band (outer + hole inside the curl) and sweep it ACROSS the full width (`sweep_x` from -W/2 to W/2).
- A raised **seat deck** (wooden slat platform) on **3 pairs of legs** standing on the plank (side view: legs between
  plank and deck) — trace the deck + legs region of the side view as its own part and place it at both sides
  (legs at the side edges) + a deck plate across the width.
- **4 red cushion pads** on the deck (side view red mask; tops slightly rounded — use `taper` or a 2-step box).
- **Gold rope** along both sides, hanging in 3 loops between the legs and up to the curl (`tr.curve_tube`, radius ~0.04).
- Colours: wood light `#d9a060`, wood dark `#a86a30` (undersides/edges), red `#d02a2a`, rope gold `#e6b84a`.

## Size / delivery
Length 6 studs (front of curl to back end), width from the top view ratio, budget <= 1200 tris.
`lpm.finish_roblox("Sled_Toboggan", parts, P, budget=1200)` → `lpm.export_roblox(objs, "models/Sled_Toboggan.fbx")`,
save `models/toboggan.blend`. Seat point (x, y, z) on the cushions into `manifest.json`.

## Gates
side IoU >= 0.90, top >= 0.88, aspect <= 5 %, `bl_qa.gates` PASS. Max 3 rounds, one cause per round.

## Output
`recipes/toboggan.py`, `recipes/toboggan_gate.py`, `claude_gate`-style folder `toboggan_gate/` with renders + diffs,
`codex_work/toboggan_compare.png` (hero ref | our hero | side ref | our side | top ref | our top),
`review/toboggan_hero.png` + `_turntable.png`, `codex_work/REPORT_toboggan.md`, `LESSONS_toboggan.md`,
`SKILL_UPGRADES_toboggan.md`.
