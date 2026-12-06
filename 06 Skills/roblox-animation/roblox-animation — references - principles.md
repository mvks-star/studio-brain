---
type: source
tags: [snapshot, roblox-animation]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/references/principles.md"
---
> Снимок `rstudio-skills/roblox-animation/references/principles.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

# Animation craft for Roblox block characters (checklist + starting numbers)

The style source is `references/etalon-r6.md` (owner 2026-12-05). This file keeps only the general IK/FK table and
the checklist.

## IK vs FK — decide per body part, per moment
| Situation | Legs | Arms |
|---|---|---|
| Walk / run / sprint | IK, feet planted on contact frames | FK swing (opposite to legs) |
| Idle / breathing | IK, both feet planted the whole loop | FK, small drift; IK if a hand rests on a hip/weapon |
| Attack with a one-hand weapon | IK (stance, weight transfer onto the front foot) | FK for the swing arc, IK for the off hand if it touches |
| Two-hand weapon / carry / push | IK | IK, both hands on the object (parent IK targets to the object/bone) |
| Jump / fall / airborne | FK in the air, IK on take-off and landing frames | FK |
| Ledge / climb / wall | IK | IK on the grip points |
| Emote standing | IK | FK (or IK if hands touch the body) |
Switching mid-clip: key the IK/FK property on the frame before the change and match the pose on both sides
(no jump). R6: limbs are single parts → "IK" = aim the limb at a target; still plant targets for stable stance.

## Checklist (the critic uses it too)
1. **Weight**: the body sits over the support foot; heavier = lower and slower. Root bobs down on contact, up on push.
2. **Contacts**: planted feet do not slide (`foot_slide` < 0.05), hands on objects stay on them.
3. **Anticipation → action → follow-through → recover** for every attack/jump (anticipation opposite to the action).
4. **Overlap / drag**: head and arms lag the torso by 2-4 frames (60 fps); nothing starts and stops together.
5. **Arcs**: hands and feet move on curves, not straight lines (check the trail of a hand over the clip).
6. **Spacing**: ease out of extremes, fast in the middle; holds 4-8 frames on impacts so they read.
7. **No twinning**: left and right are never mirror-identical on the same frame (except a deliberate pose).
8. **Silhouette**: each key pose reads from the in-game camera (behind, above) — check the `game` view.
9. **Loop**: first = last, no pop; cycle speed matches the game's WalkSpeed (feet must not skate in game).
10. **Light**: as few keys as the motion needs; bake only at export.

## Timings — RETIRED (owner 2026-12-05)
The old "starting timings" table was general practice, never tested, and the owner judged the result garbage.
Use `references/etalon-r6.md`: measured walk, run, idle, attack, reaction and dash numbers from the owner's reference set.
