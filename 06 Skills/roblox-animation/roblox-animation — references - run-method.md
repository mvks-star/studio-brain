---
type: source
tags: [snapshot, roblox-animation]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/references/run-method.md"
---
> Снимок `rstudio-skills/roblox-animation/references/run-method.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

# R6 run — the keyed-pose method (research 30.11, owner: "smooth but boring" → this)

Sources (read/watched 30.11):
- YouTube FoKSBfFGDBI "How to Make a Roblox Run Animation in Blender" (transcript): R6IK, end frame 40; key 0 = contact
  (torso leaning forward and angled down, front arm reaching out, back arm raised — "exaggerate, it's Roblox", back foot
  already in the air), copy pose → frame 20 paste X-flipped, frame 40 paste; key 10 passing (raise the back leg more),
  key 5 down, key 15 up; mirror 5/10/15 to 25/30/35; Graph Editor → Ctrl+E Make Cyclic (removes the pause at the loop).
- YouTube wN-yiykwzio "Easily Animate Roblox Run Cycle" (transcript): pose from a classic run key-pose sheet at frames
  1, 3, 5, 8, 12; the down key is lower; then copy + paste flipped.
- AnimSchool "The Key Poses of a Run Cycle": Contact > Down > Push > Peak; Down = lowest/squash; Peak = highest, airborne.
- DevForum (tips-on-animating, tips-on-smooth-animation): spacing sets speed, ease in/out, overlap via offset keys, avoid
  an obvious loop. A run cycle ≈ 0.6-0.8 s.
- Showcases 01I1SHr2FAI etc.: camera orbiting, too small to measure — not used.

Why my earlier runs failed: sine curves = even, robotic ("boring"); procedural fitting/IK per frame = jitter; zombie
weight/noise leaked into a human run; video fit = jittery head (grey head has no colour cue).

Recipe (`RunKeys_R6`, 40 frames @ 60 fps, FK legs via `Rig.fk_legs()`):
| key | lean | yaw | up | lead leg | back leg | front arm | back arm |
|---|---|---|---|---|---|---|---|
| 0 contact | 15 | -10 | fit | +38 | -48 (in air) | +62 out 10 | -55 out 14 |
| 5 down | 19 | -6 | fit | +14 | -62 (heel up) | +36 | -32 |
| 10 passing | 16 | 0 | fit | -10 | +36 (raised) | +4 | -4 |
| 15 up | 13 | +7 | flight 0.2 | -42 | +46 | -42 | +50 |
Then: keys 20-35 = X-flip mirror (swap L/R, negate yaw/roll), 40 = 0; arms keyed 2 frames later (drag), head keyed 3
frames later and only follows a third of the lean (steady head); Bezier AUTO_CLAMPED + CYCLES modifier on every curve;
torso height fitted ONLY at the keys (support sole on the floor, flight at the up key) — never per frame.
Check: 20 consecutive frames side + 3/4 (no jumps), spacing chart (smooth bells, no sawtooth), report + verify_fbx.
