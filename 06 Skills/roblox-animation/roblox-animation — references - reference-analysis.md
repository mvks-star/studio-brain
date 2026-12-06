---
type: source
tags: [snapshot, roblox-animation]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/references/reference-analysis.md"
---
> Снимок `rstudio-skills/roblox-animation/references/reference-analysis.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

# Reference analysis method (mandatory before any animation)

Built from the owner's reference clips (27.11): `studio-brain/03 References/files/animations/refs/`.
The owner's own working method is visible in two of them and is the base of this method:
- `R6_SwordSprint_v10_vs_clip.mp4` — **three panels per frame: YOUR CLIP | MINE vX | OVERLAY + "frame N"**.
- `R6_SwordSprint_v2_vs_reference_slowmo.mp4` — **Reference (clip) | ours with the same camera | ours on the Roblox R6 rig in
  Blender**, slowed to 12 fps so every pose can be read.
- Both use a **debug-skinned R6**: every face of every block has its own colour and a letter (FRONT, F, R, U, D), so the
  rotation of each limb is readable in a single frame.
- Other refs: multi-angle renders of a stylised R6 (run, kick string, fall/get-up, sprint) — 3 cameras per frame;
  in-game camera BACK + FRONT pairs at 60 fps (plain walk, sprint).

## 0. No reference → no animation
Every animation and every cutscene beat has a reference clip or reference frames (owner, YouTube, a game, our own
earlier clip). Write where it came from. If a beat has none, ask for one or propose 2-3 options — never invent.

## 1. Ingest (numbers before looking)
- `video-breakdown` skill / ffprobe: duration, fps, frame count, real fps (unique frames), cuts.
- Split multi-panel clips into one stream per camera (crop). Note which camera each panel is (front/back/side/3/4,
  in-game camera = behind the character, slightly above).
- Make a **6-12 frame contact sheet** to understand the whole motion first.

## 2. Find the key poses (not every frame)
- Motion energy = frame-to-frame difference per frame; **extremes and holds = local minima of motion** (where the
  pose changes direction), **breakdowns** = halfway frames between them.
- Name them by animation role: cycle (run/walk): contact, down, passing, up (both sides) · attack: anticipation,
  strike, impact/hold, follow-through, recover · idle: two extremes + breath.
- Write the key frame numbers at the source fps and the same moments at 60 fps (Roblox editor) and in seconds.

## 3. Read each key pose part by part (the pose table)
For every key pose fill one table row per part (R6: Torso, Head, L/R Arm, L/R Leg + root; R15: also lower/upper arm,
hand, foot): rotation pitch/yaw/roll in degrees (± 10° is fine at first), and what told you so:
- debug colours / letters visible on the part (which face points to the camera),
- silhouette angle of the part against the torso,
- root: height change (crouch/jump), forward lean, sideways shift.
Unknown values are marked ❓ and checked in the overlay later.

## 4. Match the camera
Set the Blender camera to the reference camera (same azimuth/elevation/lens or ortho) using the torso box as the
ruler (R6 torso 2 x 2 x 1 studs, head 1.2). Render our rig with the same debug skin (`scripts/anim_debug.py`:
`skin(PARTS_R6)` → `render_views(...)` → `unskin()`).

## 5. Pose → keys → compare with THREE sheets per key pose
1. **Reference** frame (crop).
2. **Ours, same camera, same frame** (debug skin).
3. **Overlay** 50/50 (+ frame number), plus a slow-motion side-by-side video of the whole clip at 12 fps.
Fix the part with the largest mismatch first (one part per round), then timing.

## 6. Gates
- Every key pose: overlay reads as the same pose; per-part rotation within ~10°; no part facing the wrong way
  (colour check).
- Timing: key poses within ±2 frames at 60 fps; holds the same length; loop closes without a pop.
- Owner review of the slow-motion side-by-side = final gate.

## 7. Cutscene scenario (when the animation is part of a cutscene)
Before animating write the beat sheet: beat · what happens · reference for this beat · camera (shot, lens, move) ·
duration (s) · sound/VFX cue. Use the `roblox-cutscenes` skill for the camera/letterbox side. Every beat needs a
reference (step 0).
