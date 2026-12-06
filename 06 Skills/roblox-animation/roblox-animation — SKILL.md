---
type: source
tags: [snapshot, roblox-animation]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/SKILL.md"
---
> Снимок `rstudio-skills/roblox-animation/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-animation
description: Roblox character animation in the owner's ETALON style (measured from his reference R6 walks, run, idle and 40 combat clips - timing, key poses, overlap, two combat styles, combo chaining) - built in Blender with R6 and R15 block rigs (our R6IK and MrXen0 R15 rigs), IK-first posing (planted feet, hands on contacts), reference analysis (key poses, part-by-part pose tables, debug-coloured rig, same camera), the owner's three-panel comparison (YOUR CLIP | MINE vN | OVERLAY + frame) and slow-motion side-by-side, critic pass, numeric gates (foot slide, loop pop, root drift), baking to Roblox-named bones and verified FBX export, plus cutscene beat sheets. Use whenever the user asks for an animation, a run/walk/idle/attack/emote/cutscene animation, to copy or match an animation from a video or game, to analyse animation references, or to work with the R6/R15 Blender rigs.
---

# Roblox animation (ETALON style, references first, IK first, the owner's comparison scheme)

## ⛔ Style = ETALON (owner 2026-12-05) — read `references/etalon-r6.md` before every animation
The owner's R6 reference set is **the standard**. The old defaults (procedural sine cycles, the "starting timings" in
`principles.md`, the SKATER fight style) were judged "complete garbage" and must not be used as a style source.
- **Every clip** (walk, run, idle, attack, reaction, dash, traversal) starts from the etalon numbers: timing, hit %,
  end hold, crouch, lean, twist + head counter, back-leg reach, overlap chain, combo chaining.
- **Combat:** pick Style A (full body, legs work) or Style B (torso only, legs locked to the torso) per game. Keep one style per combo.
- **Production:** bake 60 fps, Linear. Priorities and markers as in the etalon (`Hit`, `Event`, `Pause`). Mirrors for L/R.
- **Gate:** `scripts/analyze_keyframes.py` on our clip. Its numbers must sit inside the etalon ranges (checklist §7), before the owner sees it.
  Our Blender clip → `scripts/blender_dump.py` (same line format) → the analysers in Blender's own python.exe + `scripts/cv2_stub/` (no system Python needed).
- **Read any Roblox animation exactly** (a reference, a bought pack, a clip in a place):
  - `scripts/dump_keyframes.luau` (Studio → disk, chunked) → `analyze_keyframes.py` (metrics + key-pose sheets) → `keyframe_deep.py` (pose tables, overlap).
  - Prefer this to video when the KeyframeSequence exists.
- A clip the owner sends for one job beats the etalon for that job. If it is good, measure it and add it to the etalon file.

> Shared rules: references beat taste; no uploads to Roblox (the owner imports and publishes animations);
> never write keys/tokens; save every reference, rig and result in the vault and push; never save over the
> vault rig files (work on a copy).

Tools (run inside Blender via MCP `execute_blender_code` or `blender --background --python`), tested 30.11 on both rigs:
- `scripts/anim_tools.py` — `Rig("R6"|"R15")`: `start`, `r6_rigid_legs` (R6: always first), `ik`, `ik_parent`, `pose`, `key_all`, `read`, `mirror_pose`,
  `plant`, `close_loop`, `sole`, `foot_slide`, `contact_speed` (in-place walk/run), `joint_gap`, `report` (gates),
  `export` (bake + FBX), `verify_fbx` (re-import check), `walk_cycle` (R6 in-place walk in one call: a variation =
  only a `body(t)` dict), `probe` (which way each axis moves a limb - run before posing), `tip`, `spacing_chart`
  (paths + speed graph: read it before showing anything); helpers `impact`, `tremor`, `twitch`, `wobble` (weight, chaos);
  `run_cycle` (R6 run in one call: leg angle profile, flight, ground lock — reaches Roblox speed 16), `apply_fit`
  (key a cycle fitted from a video: mirror symmetry + Fourier smoothing, FK legs).
- **Default for cycles (run/walk): `references/run-method.md` for the method, numbers ONLY from `etalon-r6.md` §5** — 4 hand-set key poses per half, X-flip mirror, Bezier +
- ~~Fight clips: `references/skater-fight-style.md`~~ — **replaced by `references/etalon-r6.md` §2–4 (owner 5.12)**; kept only for the R6→R15 retarget notes. Old text: SKATER timing and rules (coil 36 % → snap 18 % with torso whip + body drop → settle, head counter-rotation, guard arm, `Hit` marker at contact) and how to retarget R6 → R15 by world orientation.
- `scripts/retarget_r6_r15.luau` (Studio, Edit, via MCP): R6 KeyframeSequence → R15 KeyframeSequence by world orientation (torso twist split 40/100, head copy, two-bone IK arms 90 % reach + legs with feet kept on the ground, markers copied, absent joints left out). Review: dump per-frame part CFrames of both rigs from Studio (output > ~50 k chars is saved to a file — that is the Studio → disk channel), render boxes side by side in headless Blender (`studio-brain/03 References/files/animations/work/combat_r15/render_compare.py`).
  Cycles modifier, overlap offsets. Procedural sines look robotic; per-frame fitting/IK looks jittery (owner 30.11).
- `scripts/pose_from_video.py` — **match a reference video 1:1**: headless Blender fits the R6 pose to every frame by
  render-and-compare (camera calibration, per-frame descent). Use it whenever the owner says "like this video".
- `scripts/three_panel.sh ref.png ours.png vN frame out.png` — the owner's YOUR CLIP | MINE | OVERLAY panel.
- `scripts/anim_debug.py` — `skin(parts, "faces"|"sides")`, `render_views(..., color="MATERIAL"|"TEXTURE")`,
  `pose_table`.
- **`scripts/curve_bake.py` — default for one-shot clips and cutscenes (tested 5.12, horror set):** channels as key lists
  with PCHIP easing + layers (breath, tremor, flinch, arm drag by lag), baked every frame at 60 fps; R6 rigid legs solved
  to planted feet each frame (slide 0 by construction), steps with lift, FK legs blended in for sitting/kicks. Full example:
  studio-brain `03 References/files/animations/work/horror_2026-12-05/build.py` + `cutscene_spec.py`.
- `scripts/stills.py` — character-relative FRONT / SIDE / back-3/4 ortho stills for chosen frames (review without video).
Load: `g = {}; exec(open(r"<skill>/scripts/anim_tools.py", encoding="utf-8").read(), g); R = g["Rig"]("R15")`.

## 0. Reference is mandatory
No reference → no animation. Save every reference in `studio-brain/03 References/files/animations/refs/` with a note
(where from, what it shows). For a cutscene, every beat has its own reference. No reference for a beat → ask, or
propose 2-3 options; never invent.
**Exception (owner 5.12):** the owner explicitly asks to invent ("no reference, be creative") → the etalon numbers are the
reference; write the beat sheet (beat · time · emotion · cue) first and say in the delivery note that the motion is invented.

## 1. Analyse the reference — `references/reference-analysis.md`
YouTube/X link without a file: built-in browser → canvas frame sheets → screenshots (saved as files) — see
`references/lessons.md` 30.11; never install a downloader. Numbers first (fps, frames, real fps, cameras), contact sheet, **key poses from motion minima**, a **pose table per
key pose** (each part's rotation, what showed it), timing converted to 60 fps. Also mark **contacts**: which foot/hand
touches what, from which frame to which frame — they become IK plants (step 3).

## 2. Rig — `references/rigs.md`
- Copy the rig from the vault (`03 References/files/animations/rigs/<Rig>/<Rig>.blend`) to a work folder and open
  the copy (`load_ui=False, use_scripts=False`). Scene 60 fps (`R.start` sets it).
- **Both rigs face +Y** (front), up +Z, character left = −X. Units: 1 Blender unit = 1 stud.
- R6IK: animate `Armature`; Roblox skeleton = hidden `__Rig`. Its own texture has FRONT/BACK/F/B letters — render
  it with `color="TEXTURE"` when letters help.
- R15 MrXen0: animate `Roblox_R15` controls; Roblox bones are the 16 named ones (`ROBLOX["R15"]`).

## 3. IK first (owner 30.11: IK makes animation alive and realistic) — `references/principles.md`
- **Legs: always IK** when a foot touches the ground (walk, run, idle, land, attack stance, standing emotes).
  Move the body (`ROOT`/`TORSO`, R6 `MasterControl`/`Torso`), keep feet planted with `R.plant(side, f0, f1)`.
  Planted feet are the main thing that makes weight read; gate: slide < 0.05 studs (`R.report(contacts=...)`).
- **Arms: IK when the hand touches something** (two-hand weapon grip, ledge, wall, push, carry, hand on hip/knee) —
  `IK_Hand.*` + `POLE_ARM.*` on R15, grip targets `Agarre1/2` on R6. **FK for free swings** (run arm swing, punch
  arc, wave, throw follow-through) — arcs are cleaner in FK. Switch per action with `R.ik("arm", "L", False, frame)`
  (keyed, so one clip can go IK → FK → IK). Use IK where it helps, not by habit.
- R15 knees/elbows aim at their poles: pole in front of the knee (+Y) / behind the elbow (−Y); key the pole when the
  knee must turn (lunge, crouch turn). R15 `FOOT_ROLL.*`: heel strike → flat → toe-off on every step.
- R6 legs and arms are one part each: the IK target only aims the limb. R6IK leg chain is at full reach at rest:
  dropping `Torso` tilts the leg blocks (reads as bent knees) — for straight legs key the foot targets 0.05 lower;
  move the body with `Torso`, never `MasterControl` (it carries the foot targets). Details: `references/lessons.md`.
- In-game IK (feet on slopes, look-at, hand on a door) is a runtime layer: Roblox `IKControl` (Type Transform /
  Position / Rotation / LookAt; EndEffector, Target, ChainRoot, Pole, Weight, SmoothTime) on the Humanoid — not baked.

## 4. Pose and key
Key poses first (extremes, `R.key_all` on each so in-betweens cannot drift), then breakdowns, then timing/spacing
(ease in/out on extremes, overlap: head and arms 2-4 frames behind the body). Cycles: build one side, then
`R.mirror_pose(half, src_frame=first)`; loops end with `R.close_loop()` (Roblox does not interpolate last → first).
Timings and poses: `references/etalon-r6.md` (the old table in `principles.md` is retired). Craft checklist: `principles.md` + etalon §7.

## 5. Compare — the owner's scheme (mandatory, from his own clips)
Two formats, both from the owner's reference clips (`refs/R6_SwordSprint_v10_vs_clip.mp4`, `..._v2_..._slowmo.mp4`):
1. **Per key pose, three panels:** `YOUR CLIP | MINE vN | OVERLAY` + "frame N" — same camera, same debug skin,
   overlay 50/50. Version number goes up every round (v1, v2 … v10).
2. **Whole clip slow motion (12 fps), three panels:** `Reference | ours, same camera angle | ours on the rig in Blender`
   (plain grey viewport), so every pose can be read.
Debug skin must match the reference's look:
- `skin(parts, "faces")` — owner's comparison skin: each face by direction (front red, back maroon, up blue, down
  orange, right green, left purple). Letters (F/R/U/D) exist only on the R6IK texture.
- `skin(parts, "sides")` — the multi-camera reference clips (Brawler, UmaRun, A0vC06, Jukhfl): head purple, torso
  rose, arms green, one leg green and one purple.
- In-game refs (`ref_1`, `ref_2`): BACK (in-game camera) + FRONT, plain grey avatar → render `views=("game", "front")`.
```
ffmpeg -i ref.png -i ours.png -filter_complex "[0]scale=-1:540[a];[1]scale=-1:540[b];[a][b]blend=all_mode=average[o];[a]drawtext=text='YOUR CLIP':x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black[a2];[b]drawtext=text='MINE v3':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black[b2];[o]drawtext=text='OVERLAY':x=8:y=8:fontsize=22:fontcolor=lime:box=1:boxcolor=black,drawtext=text='frame 14':x=w-140:y=h-34:fontsize=22:fontcolor=white[o2];[a2][b2][o2]hstack=3" sheet_f14_v3.png
ffmpeg -framerate 12 -i ref_%04d.png -framerate 12 -i ours_%04d.png -framerate 12 -i rig_%04d.png -filter_complex "hstack=3" slowmo_v3.mp4
```
On this PC every `drawtext` needs `fontfile='C\:/Windows/Fonts/arialbd.ttf':` (colon escaped; no fontconfig →
ffmpeg crashes without it).
Then a **critic pass**: a fresh subagent (or Gemini when available) gets the sheets + the `report()` numbers and
returns numbered faults per frame (stiff, no weight shift, arm moves body doesn't, foot slides, snaps to idle, twinning).
Fix one part per round. Log: `frame 14 — no weight on front foot → TORSO −0.15, over L foot · v3 · all frames approved`.

## 6. Gates (all pass before showing the owner)
- `R.report(contacts=...)`: fps 60, no missing Roblox bones, root drift 0 (in place), loop pop < 1, foot slide < 0.05.
- `R.joint_gap()` < 0.05 per limb (no detached limbs). Walk/run in place: `R.contact_speed(...)` spread < 15 %, side
  drift < 0.05, both feet the same speed; note that speed (studs/s) for the game: `AdjustSpeed(WalkSpeed / speed)`.
- Each key pose reads as the reference in the overlay (no part showing the wrong face colour), parts within ~10°,
  keys within ±2 frames at 60 fps.
- Critic: all frames approved. Then the owner reviews the slow-motion three-panel video = final gate.

## 7. Deliver
`R.export(path)` bakes the Roblox-named bones (visual) into a clean copy with only those bones and writes FBX
(armature only, this action, 60 fps, FBX unit scale, Forward −Z / Up Y, no leaf bones, NLA/all-actions off);
`R.verify_fbx(path)` must say `pass` (max error < 0.01 studs; Blender's importer shifts keys by +1 frame — expected).
Save to `studio-brain/03 References/files/animations/out/<Name>_<R6|R15>.fbx` + a note: priority
(Core < Idle < Movement < Action < Action2-4), looping yes/no, length, contacts, which game uses it.
The owner imports it in Studio and publishes (Claude never uploads).
- Import path ❓ (not in the official docs, confirm on the first test): Animation Editor → select the rig → ⋯ →
  Import → From FBX Animation; the Studio rig must use the same part/bone names (R6 standard rig / R15 rig).
- The docs say the editor runs at 30 fps by default — our keys are 60 fps; check the imported timing on the first test.
- Root motion: `HumanoidRootPart` stays still (our rigs do; `report` checks it) — the clip plays in place.
- Replacing default Run/Jump: the last keyframe is named "End" (case-sensitive).

## Cutscenes
Beat sheet first (beat · reference · camera · duration · cue), then the animations per beat; camera/letterbox/subtitles
with the `roblox-cutscenes` skill.

## Lessons
`references/lessons.md`: every run adds "problem → what worked". Read it before starting.
