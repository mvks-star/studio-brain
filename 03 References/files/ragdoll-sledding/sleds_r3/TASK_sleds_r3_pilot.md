# TASK — PILOT: ONE sled (9 Sleigh) with route A+

Read `TASK_sleds_r3.md` in this folder fully: method, references, sizes, gates, delivery and report rules all apply.
**Build ONLY sled 9 — Santa's Sleigh** (sheet `refs/02_sleds_6-10.png`, 4th column). It failed rounds 1-2 (IoU 0.78-0.81,
scrolls became straight bars). This run tests the new method before the other 9 sleds.

Required:
1. Audit table for the Sleigh in `codex_work/AUDIT_sleigh.md` BEFORE code (parts -> builder, ratios measured on the
   side and top crops, signature details, colours as hex measured from the reference).
2. Recipe `recipes/sleigh.py` (parameters at the top, rerunnable in background Blender).
3. Signature details as geometry: S-shaped red body side outline, gold curled scroll trim along the body edge,
   gold runners with front curls rising up and back, small scroll loops between body and runners, red seat with back.
4. Gates: IoU side >= 0.85, top >= 0.85, aspect <= 5 %, `bl_qa.gates` PASS, max 3 rounds.
5. Output: `models/Sled_Sleigh.fbx`, `models/sleds_r3.blend`, `review/sleigh_hero.png`, `review/sleigh_turntable.png`,
   `codex_work/sleigh_compare.png` (hero ref | our hero | side ref | our side | top ref | our top), manifest entry.
6. Report `codex_work/REPORT_sleds_r3_pilot.md`, LESSONS and SKILL_UPGRADES as BLENDER_BASE says — especially what in
   `lpm.py` / `lpm_kit.py` / `bl_qa.py` / `lpm-rules.md` was wrong, missing or slow.
