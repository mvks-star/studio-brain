---
type: source
tags: [snapshot, roblox-animation]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/references/skater-fight-style.md"
---
> Снимок `rstudio-skills/roblox-animation/references/skater-fight-style.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

> **REPLACED 2026-12-05:** the owner rejected this style ("combat is crap"). The style source is `etalon-r6.md`. Keep this file only for the R6 → R15 retarget notes at the end.

# SKATER fight style (fist combat) — measured 2.12 from the author's KeyframeSequences

Source: SKATER STUDIOS "First-Person Fist Combat System" (`03 References/files/skater/First-Person Fist Combat System.rbxl`,
`workspace.Animations.*.AnimSaves`, R6). Copy in Ragdoll Sledding `ServerStorage.SkaterAnimations`.
Numbers below are Motor6D `Pose.CFrame` Euler XYZ in degrees (R6 motor frames: Torso Z ≈ body yaw).

## How the clips are built
- **Third person (what others see):** baked at ~60 fps (31 keys / 0.5 s), all Linear easing — made in an external
  tool and baked, not hand-eased in the Roblox editor. Priority Action.
- **First person (arms in view):** hand-keyed, sparse (10-11 keys), Linear; they move the viewmodel joints
  `LArm`/`RArm` (arm root near the camera) and `Left Arm`/`Right Arm` — rig-independent.
- **Marker `Hit`** on the contact frame (TP 0.27 s, FP 0.30 / 0.32 s): the client starts the hitbox on it. Every
  attack clip we make keeps a `Hit` marker at contact.

## Punch (0.50 s; Punch2 = mirror of Punch1)
| Phase | Time | What happens |
|---|---|---|
| Guard / start | 0.00 | boxing guard: torso turned ~65° to the punching side, head counter-turned (−63°) so the face keeps looking forward, punching arm cocked up (X −90°), guard arm up across the face |
| Coil | 0.00-0.18 (36 %) | torso keeps winding (64 → 91°), body **drops** (Y −0.16 → −0.42), guard arm pulls in |
| Snap | 0.18-0.27 (18 %) | torso whips through to the other side (91 → −28° in ~0.09 s), body drops to −0.98 (deep weight), punching arm extends, **Hit** at 0.27 |
| Overshoot | 0.27-0.33 | torso keeps turning to −65°, body rises back up (−0.98 → −0.08) |
| Settle | 0.33-0.50 (33 %) | near-hold, tiny drift — no snap back to idle inside the clip (the next punch / idle takes over) |
Rules taken: big torso rotation drives the punch (arm follows the body); head counter-rotates (Head Z ≈ −Torso Z)
so the gaze stays on the target; the body lowers on the strike; the free arm stays as a guard; no idle return inside.

## Hit reaction (0.37 s; Hit2 = mirror of Hit1)
0.00 head thrown back (X +51°), torso twisted −49°, knees buckled (leg offsets) → 0.07 head whips forward (−14 → −38°)
→ 0.13-0.28 torso leans back (X −13 → −23°), arms drop to the sides → 0.37 starts recovering. Played on the victim
with priority Action4 by the server, alternating Hit1/Hit2.

## Block (loop)
Static pose, both arms crossed high in front of the face (Right Arm Z 138°, Left Arm Z −100°), torso and legs free
(walk animation keeps playing under it).

## Porting to R15 (our rule)
- Retarget by **world orientation**, not by copying Euler numbers: pose the R6 rig with the keys, read each part's CFrame
  relative to HumanoidRootPart, then rotate the R15 joints so the matching R15 parts point the same way
  (R6 Torso → R15 LowerTorso + UpperTorso, split the twist ~40/60 between Root and Waist; R6 arm → UpperArm, and add the
  elbow bend the R6 arm cannot show: guard ~90°, punch 0-20° at contact; R6 leg → UpperLeg + LowerLeg knee bend from the drop).
- Keep the timing (60 fps, Hit marker frame) exactly; then polish in Blender with the skill tools (FK arms for the punch arc,
  IK legs so the feet stay planted during the body drop).
