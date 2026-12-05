---
type: reference
tags: [animation, r6, etalon, combat, walk]
status: active
updated: 2026-12-05
---
# R6 ETALON animations (workspace Ragdoll Sledding, 2026-12-05)

The owner said on 05.12: "this is the animation standard". The style and numbers of the old animation skill were rejected.
The rules derived from these clips live in the skill: `rstudio-skills/roblox-animation/references/etalon-r6.md`. See also [[Animation Pipeline]].

## Where it came from
Roblox Studio, Ragdoll Sledding (71929033659605), `Workspace`:
- `BestWalkAnimR6` → `R6` → `AnimSaves`: 4 walks by different authors (haynob, emm1gar, Gusthavuo777, roblox_boi8913).
- `High Quality R6 Combat Animations` (R6 model): 62 KeyframeSequences, 40 unique (variants 3–5 of hits and blocks are copies). Includes:
  - 2 sets of Combat1–5;
  - DownSlam, Uptilt;
  - dashes W/A/S/D;
  - hits and blocks;
  - run, walk, idle;
  - wall run, ledge, grip pair, knocked.
- License ❓ (community models): we take style and numbers. We ship their KeyframeSequences only with the owner's ok.

## Files
- `keyframes_dump.txt`: every key of every clip (format in the skill's `scripts/dump_keyframes.luau`).
- `analyze_r6.py`, `deep.py`: the analysis. The same scripts are in the skill as `analyze_keyframes.py` / `keyframe_deep.py`.
- `metrics.json`, `deep.json`: curves at 60 fps, phases, overlap, pose tables of the cycles.
- `summary.md`: one row per clip (length, keys, priority, yaw/pitch/drop, Hit, phases).
- `sheets/*.png`: key poses, two views (3/4 front + profile), HIT frames marked. Red = torso, green = right side, purple = left side.

## Conclusions (short; the numbers are in the skill)
1. Every clip is baked (60/30 fps, Linear). Sparse keys appear only in static poses.
2. **Two combat styles:**
   - **A (legs work):** kicks, spins, crouch −0.25…−0.6.
   - **B (torso only):** legs locked to the torso, the whole body turns as one block, arms trail behind the torso by 2–10 frames.
3. **Attacks:**
   - the hit lands at 30–42 % of the clip, the strike itself takes 4–7 frames;
   - recovery is 58–70 % and ends in a 0.27–0.35 s hold;
   - the torso is fastest one frame before the Hit.
4. **Combos:** each clip starts exactly at the end pose of the previous one.
5. **Cycles:**
   - arms swing opposite to the legs, and the back leg reaches further than the front;
   - the lowest point is at contact;
   - the head counters the torso twist;
   - run: 0.533 s, lean 27°, twist ±26°.
6. **Hit reactions:** the jolt comes in the first 0.1 s, and the head follows the body.
