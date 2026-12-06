---
type: source
tags: [snapshot, claude-setup]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/claude-setup/codex/BLENDER_BASE.md"
---
> Снимок `rstudio-skills/claude-setup/codex/BLENDER_BASE.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[claude-setup]] · Репозиторий: [[rstudio-skills]]

# BASE RULES for every Codex Blender job (prepended automatically by run-codex-blender.ps1 — do not skip)

1. Read first (paths work on both owner PCs): `%USERPROFILE%\.claude\skills\blender-image-to-3d\SKILL.md` (section "Hybrid mode"),
   `%USERPROFILE%\.claude\skills\blender-image-to-3d\references\roblox-lessons.md` (mistakes already made — do not repeat them),
   `<vault>\04 Workflow\Low-poly Model Pipeline.md` (windmill method; the vault `studio-brain` contains the work folder).
   Work folders live INSIDE the vault (`studio-brain\03 References\files\<game>\...`) so both PCs see the results.
2. Build ONLY from the owner's reference images named in the task. Never invent shapes.
3. Measure before building: proportions and colours from the reference pixels (ffmpeg crops/masks, numpy).
4. Gates (in EVERY ref view: side, top, 3/4 — not only side): blockout IoU >= 0.85, forms >= 0.90, per-part numbers with `...\blender-image-to-3d\scripts\bl_compare.py`
   (diff image red/blue). Compute and report IoU for EVERY model. Up to 5 rounds per model.
5. Compares: each model rendered alone (other collections hidden), EEVEE, light-grey background like the refs,
   same view as the ref, side-by-side image saved.
6. Quality: cartoony game-asset look like the reference (bevels, rounded forms, thick draped snow), not primitives.
7. Roblox delivery: 1 unit = 1 stud, origin bottom-centre, front -Y, FBX (selected, mesh only, FBX Units Scale,
   Forward -Z, Up Y, apply modifiers). Game-ready: one mesh per material/colour, moving parts separate with
   origin on the axis. No textures unless the task asks.
8. Blender: `D:\SteamLibrary\steamapps\common\Blender\blender.exe --background <file> --python <script>`.
   Never touch the owner's open Blender window/file. Never upload anything.
9. After EVERY finished model: save .blend, export FBX, append a line to the report.
10. Keep `LESSONS_<job>.md` as you go: `problem -> what worked`. The lead folds it into the skill.
11. Learn and upgrade the method. At the end write `codex_work/SKILL_UPGRADES_<job>.md`: concrete edits for the skill
    (`SKILL.md`, `roblox-lessons.md`, `bl_compare.py`, this file), each as `wrong -> right` plus why, only general ones
    that would make the NEXT job faster or better (techniques that raised IoU, shapes that worked, time wasted).
    You cannot edit the skill folder (sandbox); the lead session applies these and pushes.
12. Save the limit: no re-reading the same files, no renders you do not compare, stop a model once it passes the gate.
13. One model at a time: build -> bl_compare -> fix -> repeat until the gate, then the next model. Never build all
    models in one procedural script and only look at the end. A report line without an IoU number = model NOT done.
16. **Reference crops:** use the crops the task provides. If you must crop: ffmpeg only (never bpy pixel loops — Blender
   rows are bottom-up, the r3 pilot built a whole sleigh against upside-down crops), then save a contact sheet
   `codex_work/crops_check.png` (sheet cell | your crop) and look at it before measuring.
15. **Route A+ is the default (owner 27.11):** read `blender-image-to-3d/references/lpm-rules.md`. Write the audit table
   (parts -> builder, ratios, 3-6 signature details, glow parts) BEFORE code; build with `scripts/lpm.py` + `lpm_kit.py`
   (lathe, sweep, grid_box+bend, handle_arc, flame) — not boxes; one cause per round; deliver with
   `lpm.finish_roblox` + `lpm.export_roblox`; review with `scripts/bl_qa.py` (gates + EEVEE hero + turntable);
   keep the hero 3/4 reference as a held-out check. Save all outputs into the vault folder named in the task.
14. Label every IoU with its method (world-registered trace / bl_compare bbox). Keep the best measured version of each
    model and restore it before export if a later round is worse.
