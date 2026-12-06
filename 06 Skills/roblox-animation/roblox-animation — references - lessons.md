---
type: source
tags: [snapshot, roblox-animation]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/references/lessons.md"
---
> Снимок `rstudio-skills/roblox-animation/references/lessons.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

# Lessons (roblox-animation)

## 27.11 — setup
- R6IK meshes are Roblox imports with rotated objects: the debug skin must classify faces by REST-pose world normals
  (`matrix_world @ normal`), not raw mesh normals (first try painted the front blue/"up").
- Open rig files with script auto-run off and read embedded scripts before running them (R15 rig UI script: safe).
- Rig folders: one `<Rig>.blend` with textures packed (R6IK came as a zip with an external texture, now packed).

## 30.11 — tools + method review (Claude, tools tested on both rigs, no animation yet)
- **Both rigs face +Y, not −Y** (R6IK look target `seguir` and R15 knee poles at +Y, `Left*` at −X; R6IK texture shows
  FRONT from a +Y camera) → the first debug skin painted the back as "front" and the views were swapped; fixed
  (DIRS/VIEWS). Always confirm the facing with the rig's own texture before reading poses.
- Debug skin must classify faces in the REST pose → `skin()` now switches armatures to REST while painting.
- `__Rig` (R6) has `hide_select` on → a copy could not be selected and the FBX came out empty; `export` clears it.
- Blender's FBX importer shifts the action +1 frame → `verify_fbx` aligns by the first key (error then 0.0000).
- After `open_mainfile` there is no `context.object` → use `view_layer.objects.active`.
- Exec'd tools need the frame range from the scene (`Rig()` reads `frame_start/end` and the action name).
- References use TWO looks: the owner's comparison clips = per-face colours with letters; the multi-camera reference
  clips = colour by side (head purple, torso rose, arms green, legs green/purple) → `skin(parts, "faces"|"sides")`.
- The owner's slow-mo format has a third panel: ours on the plain grey rig in Blender (not only reference | ours).

## 30.11 — first animation: Idle R6 (from a prompt, no reference — owner asked)
- **R6IK leg chain is exactly at full reach at rest** (hip→target 1.905 = UpperLeg 0.707 + LowerLeg 1.198) → any hip
  drop (torso bob, hip roll) bends the hidden knee and tilts the leg block backward ("knees bend the wrong way").
  Straight-leg poses: key the leg IK targets 0.05 lower (over-reach) and never drop `Torso`; bent-knee poses (run,
  crouch, landing): lower `Torso` on purpose.
- R6IK: `MasterControl` carries the leg IK targets → moving it slides the feet; move the body with `Torso`.
  `Head` has Copy Rotation of MasterControl (mix AFTER) → rotating MasterControl double-rotates the head; rotate `Torso`.
- R6IK defaults: legs IK on, arm Damped Tracks influence 0 (arms FK), head FK; influences are driven by slider bones
  (`*_Slider_Point` LOC_Y) — switch IK/FK by keying the slider, not the influence.
- Foot slide must be measured at the sole (lowest rest-pose vertices of the foot mesh), not at a bone head — the R6
  leg bone head is the hip (`Rig.sole`). The lowest-vertex set must be picked once in REST, else it jumps between edges.
- ffmpeg `drawtext` crashes on this PC without fontconfig → always pass `fontfile='C\:/Windows/Fonts/arialbd.ttf'`.
- Idle that read well (owner review pending): 240 frames, 2 breaths (torso up 0.012 + lean back 0.8°), one weight
  shift (torso X ±0.05, roll 1.2°, yaw 1.5°), head counter-nod lagging 0.06 of the loop + a 10° look in 55-88 %,
  arms out 3-3.6° with different phases (no twinning). Built from periodic sines keyed every 6 frames → seamless loop.

## 30.11 — Zombie walk R6 (prompt, no reference)
- **R6IK's knee chain detaches the leg** (leg block shifts off the hip by up to 1 stud when the hidden knee bends —
  lifted foot or dropped torso). Roblox plays bone translation → detached leg in game. Fix: `R.r6_rigid_legs()` on
  the work copy (leg = rigid block on the Roblox Hip pivot (±1, 0, 2), Damped Track to a point 0.5 outward of the
  foot target so the sole centre lands on it). `R.joint_gap()` gate < 0.05 (was 0.985 → 0.009).
- In-place walk = treadmill: a planted foot slides back at ONE speed for both feet (`R.contact_speed`, spread < 15 %,
  side drift < 0.05). Equal speed needs stride_R = stride_L × contact_R / contact_L for a limp with longer contact.
- Rigid R6 legs move the sole on an arc → fit the targets per frame (3 passes: torso ground-lock, then target y/x +=
  desired − measured sole) → speed spread 0.01, side drift 0.
- Ground lock on R6: the lowest sole of BOTH feet touches z = 0 (a vertical swing leg is longer than an angled stance
  leg, so locking only stance feet pushes the swing foot under the floor). Side effect: stance foot may hover ≤ 0.2
  while the other leg passes under the hip — normal for R6.
- In Blender MCP, call `open_mainfile` in its own `execute_blender_code` call; operators in the same call fail
  ("context missing active object").

## 30.11 — Zombie run R6 (prompt, no reference)
- **R6 run = scissors.** With rigid legs a swing leg passing under the hip is longer than an angled stance leg, so a
  walk-style stance/swing split leaves the stance foot hovering (0.25) or the swing foot under the floor. Keep
  yR = −yL (triangle wave, softened at the turns): both soles at the same height; contact = legs crossing under the
  body (window ~0.1-0.4 / 0.6-0.9 of the cycle), flight = legs spread (add hop only there, 0.12).
- **Hip roll toward the stance leg** (stance hip lower) keeps the stance sole on the floor and lifts the swing foot;
  roll the wrong way and the stance foot floats. Sway toward the stance side too.
- Ground lock per frame: contact frames → stance sole at z = 0; flight frames → lowest sole at z = hop.
- Result: both feet 6.00 studs/s, spread 0, side drift 0; arms at −95° give a 0.051 shoulder offset (rig shoulder pivot
  0.03 off Roblox's) — accept ≤ 0.06 for raised arms.

## 30.11 — 4 zombie walks from YouTube C2eVIKeCH8E (first run with a real reference)
Speed-ups now in the tools (use them, do not hand-build again):
- `R.walk_cycle(name, frames, stride, contact, lift, body=fn(t), swing_offset=fn(side,u))` = whole R6 in-place walk
  (feet, treadmill fit, ground lock, equal speed) in one call; a variation is only a `body(t)` dict. 4 walks passed all
  gates on the first build.
- `R.probe(bone, part)` = which way +25° about X/Y/Z moves the part (forward/up/in…). Run it before posing a limb.
  R6IK results: R arm X+ up/out, Z+ forward; L arm X+ up/out, Z+ back; Head X+ chin up (tilts back); Torso X+ back.
- `scripts/three_panel.sh ref.png ours.png vN frame out.png` = the owner's YOUR CLIP | MINE | OVERLAY panel.
Mistakes that cost rounds:
- Derived arm signs by reasoning → wrong twice. Then misread a forward-pointing R6 arm in an ORTHO FRONT view as
  "sticking out sideways" → always check a limb pose in two views (front + side) before changing it.
- **Torso bent forward makes arms point BACK** (arms ride on the shoulders; the top goes forward, what hangs from it
  swings back). To keep arms hanging, rotate them FORWARD by the torso pitch (L arm Z = torso X, R arm Z = −torso X).
- **R6IK Head does not inherit the torso rotation** (use_inherit_rotation off, Copy Rotation of MasterControl) → the head
  stays upright when the torso bends; key the head pitch yourself (down to follow a hunch, up to look ahead).
- R6 arms pivot 0.5 below the top (Roblox shoulder), so the arm centre moves only 0.5 per swing — judge arm angle by the
  top→bottom face direction, not the centroid.
- Rigid R6 legs cannot dip: a torso dip in body() is undone by the ground lock. Sell a limp with contact length, lift,
  head and torso roll instead.
- Front-only references (all 4 walks): forward/back angles are guesses → check them in the side view and say so.
Reference intake without downloading (no yt-dlp, no installs): open the video in the built-in browser, draw frames
into a canvas with `video.currentTime` + `drawImage` (YouTube canvas is not tainted), show the sheet on the page and take
a screenshot — screenshots are saved to `tool-results/` as files and can be copied to the vault and cropped for overlays.
Mind `video.videoWidth` (adaptive quality changes it: 640 → 854) — use fractions of the frame, not pixels. Find the
cycle length by frame-difference autocorrelation in JS (here 49 frames at 30 fps = 1.63 s for all four).

## 30.11 — owner review of the 4 zombie walks: "no weight, no chaos, steps are mini shifts, arms like cotton"
Owner rule: zombies are a heavy carcass that barely walks but steps HARD. What fixed it (v2 "H" versions):
- Steps: stride ~2x (half-stride 0.5-0.6 on R6), lift 0.45-0.6, `swing_power` 1.6-1.8 (foot hangs back, swings late,
  slams down). A symmetric sine swing reads as a "slide", not a step.
- Weight without knees: `impact()` jolts on every foot plant — torso pitches forward + rolls to the planted side and
  rings out; head gets the same jolt 0.04 later and bigger, arms 0.06 later and biggest (overlap = mass).
- Weight transfer: torso shifts ±0.14-0.16 over the stance foot and rolls 7-10°.
- Heavy arms = dead weight: pendulum against the legs (12-18°) lagging 0.08 + a forward flop after each plant.
- Chaos: `wobble()` on every axis (no two cycles look mechanical), `twitch()` head snaps / arm spasms at odd times,
  `tremor()` ~8 Hz shake on a raised arm. All loop-safe (integer harmonics).
- A hand "on the face" must cover the face in the front view, not reach forward.
Speed (owner asked to match Roblox walk speed): Roblox default Humanoid.WalkSpeed = 16 studs/s. R6 legs are 2 studs,
so a planted foot can travel ~2.3 studs per step at most (±35°). Ground speed = travel / stance time → 8 studs/s needs a
~0.5 s cycle, 16 studs/s ~0.25 s: those are runs, not heavy walks. Heavy slow walks land at 1-3 studs/s; decide per
game: NPC WalkSpeed to match, or accept foot skating (Roblox's own animations skate) and scale with AdjustSpeed.

## 30.11 — owner refs 02 Yürüme (walk) + 03 Koşma (run), R6 at 60 fps; zombie walks v3
- Owner style (refs `owner_2026-11-30/`): walk cycle 50 f (0.83 s), run 38 f (0.63 s); legs swing ±35° (walk) and the
  back leg kicks up to horizontal (run); arms swing ±40° (walk) to horizontal (run) AND open away from the body
  (abduct 10-30°, twist); torso yaws against the legs and rolls. "Arms/legs can leave the body — looks 10x better."
  IK matters for the FEET only (planted, no skating); arms/legs may move freely.
- Our first zombie passes were too timid: half-strides 0.3-0.6 and arms glued to the torso. v3: half-stride 0.85-0.95,
  lift 0.65-0.85, swing_power 1.7-1.8, small outward swing of the leg (swing_offset 0.12), arm swing 20-42° + out 14-28°
  + twist ±10°, torso yaw ±10° against the legs. Ground speed rose 1.0 → 2.3-2.8 studs/s on a 70-frame cycle.
- Tremor on a raised arm: amp 0.5-0.6° max (2.5° read as "too shaky" to the owner). A hand "in front of the belly" must
  be clearly lifted away from the torso (Z −55..−60), not hugging it.
- `R.spacing_chart(png)` (owner's example picture `refs/owner_2026-11-30/spacing_chart_example.png`): paths with a dot
  per frame + speed graph. Reads at a glance: spiky speed = jitter/tremor, bell-shaped swing speed = no foot slam,
  torso spikes at plants = impacts working. Make one for every animation before showing the owner.
- Reference videos from the owner's PC: copy into the vault first, then analyse with ffmpeg (side/front halves, one
  cycle sheet at native fps via `select='lt(n,N)*not(mod(n,k))'` + `-fps_mode passthrough`; `-vsync` is gone in ffmpeg 8);
  cycle length via frame-difference autocorrelation (perl on a 32x36 grey raw dump - no Python on this PC).

## 30.11 — Run R6 from the owner's 03 Koşma (38 f): `run_cycle`
- `R.run_cycle(name, 38, body=fn, leg_keys=[(t, deg)...])`: legs follow an ANGLE profile from the hip (touchdown +40,
  toe-off −40 at 0.27, heel kicked back −100 at 0.5, knee drive +72 at 0.82), flight hop, stance ground-lock, sole
  speed fitted by angle corrections. Built and passed all gates on the first call; 3 body passes to match the ref.
- A real R6 run DOES reach Roblox speed: ±40° stance over 27 % of a 38-frame cycle = 16.85 studs/s (default WalkSpeed
  16 at 1x). Heavy walks cannot (see zombie notes) — speed comes from stance angle and stance time.
- Owner's run: arms forward ~100° (above horizontal) / back ~70°, torso lean −20°, torso yaw ±26° — sign check: at the
  left-foot touchdown the side camera (character's right) sees the FRONT of the torso; our first try showed BACK →
  flip the yaw. Compare the face letters (FRONT/BACK) in the side view to get yaw signs right.
- Strong torso yaw + big forward arm swing makes arms look T-posed in the FRONT view: keep abduction small (10-18°) when
  the yaw is large.
- Framing for the three-panel: the owner's clips use a close perspective camera (character ≈ 70 % of the height);
  ortho 7.4 / target z 3.0 at 480x510 gets close. Crop the ref halves (front | side) from the 1920x1080 clip.

## 30.11 — owner: "the run is terrible" — style leak
- **Weight/jolts/wobble/twitch/tremor are a STYLE for a brief that asks for them (zombies, drunk, injured), never a
  default.** I carried the zombie impacts + wobble into a normal run → owner: terrible. Default = clean motion that
  matches the reference exactly; add character noise only when the owner asks for that character.
- "Match the reference" = key the reference's poses (pose table per key frame, overlay until it lines up), not a
  procedural approximation tuned by eye on 3 frames.
- Run v5-v8: I read the reference angles from a close PERSPECTIVE camera and over-estimated them (arms back −120°,
  forward +95°, leg kick −95°) → owner: "arms and legs go way too high, too heavy". v9 (accepted direction): arms
  +68 / −75°, back kick −70°, stance ±32°, torso lean −24°, yaw ±18°, no character noise. Rule: perspective
  foreshortening exaggerates limbs near the camera — when an angle reads extreme, take the smaller value, and send
  the owner the synced ref-vs-ours video early (top = ref, bottom = ours, same frames) instead of many still rounds.
- Clean run speed with these angles: 11.5 studs/s (AdjustSpeed(WalkSpeed / 11.5); WalkSpeed 16 → ×1.4).

## 30.11 — Run 1:1 by FITTING the reference (the method that finally matched)
Owner: "it's jerky, arms too high, make it 1:1, max effort; maybe drop IK". What was wrong: (1) `run_cycle` legs =
piecewise-linear angle keys + per-frame IK foot-fit corrections → sawtooth foot speed on the spacing chart = jerky;
I generated the chart and did not open it. (2) Angles read by eye from a close perspective camera.
What worked (`scripts/pose_from_video.py` + `Rig.apply_fit`):
1. Crop the ref clip into per-view frames (front/side, 192x204) with ffmpeg.
2. Headless Blender on a rig copy: legs become FK blocks on the Roblox hip pivot (no IK), the rig is coloured like
   the ref (X faces green, Y red, Z cyan, head grey), images reduced to hue labels, loss = label mismatch.
3. Calibrate both cameras on 4 frames (0, 9, 19, 28) from rough guesses, alternating camera / pose descent (4 min).
4. Solve every frame by coordinate descent starting from the previous frame (38 frames ≈ 10 min, ~0.14 s per eval).
5. `R.apply_fit(json, name, symmetric=True, harmonics=6)`: mirror-average f with f+N/2 and Fourier low-pass over the
   loop → seamless and smooth (chart: no sawtooth), FK keys every frame, export + verify.
Result: overlays line up in both views (FRONT letters coincide). Fitted peaks: arms forward ~100°, legs back ~90°,
lean ~25°, yaw ±21°, back arm mostly OUT (37°) rather than back — the thing I kept getting wrong by eye.
Rules: for "make it like this video" use the fitter first, hand-keying only for fixes; ALWAYS open the spacing chart
before showing; IK only for planted feet when the brief needs it — a video match is FK.

## 30.11 — owner: fitted run "head jerks, ragged between frames"; simple sine run "smooth but boring"
- Judge by the VIDEO / consecutive frames, not by numbers: the video fit matched the poses but the head (grey, no colour
  cue) jittered and in-betweens looked ragged.
- What the owner liked best so far: keyed key poses + Bezier + cyclic (`references/run-method.md`), researched from
  Roblox Blender tutorials. Use it as the default for cycles.

## 05.12 — owner: "the old skill's animations and style were complete garbage; THIS is the animation standard"
- The owner's reference set (Ragdoll Sledding workspace: `BestWalkAnimR6` with 4 walks, `High Quality R6 Combat Animations` with 62 clips) is now the style source: `references/etalon-r6.md`. The old timing table and the SKATER style are retired.
- **Read KeyframeSequences directly instead of guessing from video.** `dump_keyframes.luau` → `analyze_keyframes.py` → `keyframe_deep.py`.
  - The MCP result is cut at ~100k chars, and anything over ~50k lands in a tool-results file. So dump in ~94k chunks with a cursor in `_G`; 44 clips took 7 calls.
- **Gotchas:**
  - `cv2.imwrite` silently writes nothing on a Cyrillic path → `cv2.imencode` + `open(...).write`.
  - The box renderer first mirrored the view (character right drawn on the right while the faces were sorted for a front camera) → camera in front means x = −X.
  - Unwrap angles before taking ranges: spins and flips gave fake 354° ranges.
- **Findings that changed our rules:**
  - etalon clips are all Linear and baked at 60/30 fps;
  - two combat styles (legs work / legs locked);
  - the hit lands at 30–42 % with a recovery of 58–70 % that ends in a 0.27–0.35 s hold;
  - the torso peaks 1 frame before the Hit;
  - each combo clip starts exactly at the previous end pose;
  - the head counters the torso twist in cycles but follows the body in hit reactions.

## 05.12 — skill test: invented horror set (loop 4 s + cutscene 15 s), R6, owner asked "no reference, be creative"
Result: `Survivor_FlashlightScan_R6` (Idle loop) + `Survivor_WhisperBehind_R6` (15 s, 10 beats). All gates passed on the
first build; two visual rounds (v1 → critic → v2). Owner review pending. Work: studio-brain `03 References/files/animations/work/horror_2026-12-05/`.
- **Owner asks to invent → the etalon is the reference.** Write the beat sheet first (beat · time · emotion · cue), then
  numbers from `etalon-r6.md` (reaction jolt ≤ 0.1 s, settle ~0.27 s, hold; breathing; overlap head → torso → arms).
- **Method that worked: `scripts/curve_bake.py`** = channels as key lists (time, value) with monotone cubic (PCHIP)
  interpolation (no overshoot, flat at extremes = natural ease, continuous speed) + additive layers (breath with a
  variable rate integrated to a phase, 8 Hz tremor, a flinch helper) → baked EVERY frame at 60 fps, Linear, like the
  etalon. Overlap for free: arm drag = `yaw(t - lag) - yaw(t)`, different lag per arm (no twinning).
- **Planted feet on rigid R6 legs, exact:** per frame solve the leg direction so the sole's HORIZONTAL position equals
  the foot target (height emerges from the torso height); a step raises the sole by `lift` above that emergent height
  (continuous at both ends). Foot slide 0.000 by construction, no IK constraint, no jitter. FK legs (sitting, kicks)
  blend in with a slerp weight.
- **The etalon gate now works on our clips:** `scripts/blender_dump.py` writes the Roblox Motor6D format from Blender;
  `analyze_keyframes.py` + `keyframe_deep.py` run in Blender's own python.exe (numpy) with `scripts/cv2_stub/` (no
  system Python on the owner's PC).
- **Review without watching video:** `scripts/stills.py` = character-relative FRONT / SIDE / back-3/4 ortho stills for
  chosen frames (the camera follows the torso yaw), plus a 0.5 s contact sheet of the follow camera. Arms and torso
  are both 1×2 in a side view: find the torso by where the head sits.
- **Critic pass found what numbers can't:** v1 beats B1/B4/B8 were readable in curves but invisible on screen
  ("tiles look identical"). For a cutscene, make every beat change the SILHOUETTE: sweeps ±15–25°, startle lean 12° +
  0.12 up, scoots 0.5 stud with a 15° forward rock, head "no" ±24°. The critic misread cropped tiles twice (e.g. "wall
  too far") → check its claims with a number (`wallcheck`: min distance of body vertices to the set) before fixing.
- **R6 sitting:** hips float ~0.5 above the floor when the legs are horizontal (leg thickness) — that is the R6 standard
  sit; a backward fall reads as "sitting down" only if the torso stays fairly upright (−20…−30°) while the hips drop
  and the legs swing forward over ~0.5 s; leaning −40° made it a falling plank.
- **Cutscene clips move the torso away from HumanoidRootPart** (turns, steps, crawling): fine for a cutscene with an
  anchored HRP — say so in the delivery note. Blender action markers do not reach Roblox through FBX ❓ → list the cue
  times (`Knock 2.5`, `Scare 9.0`…) in the note.
- Pitfalls: ffmpeg `%04d` image input stops at the first gap (rendering every 2nd frame) → renumber into `seq_*/`.
  Renders of a 15 s clip are ~360 MB → delete frames, keep videos and sheets.
