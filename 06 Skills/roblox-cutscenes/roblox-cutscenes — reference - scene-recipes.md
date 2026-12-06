---
type: source
tags: [snapshot, roblox-cutscenes]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-cutscenes/reference/scene-recipes.md"
---
> Снимок `rstudio-skills/roblox-cutscenes/reference/scene-recipes.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-cutscenes]] · Репозиторий: [[rstudio-skills]]

# Scene recipes

## Shot language (Director:Shot)
| Shot | Position | LookAt | FOV | Use |
|---|---|---|---|---|
| Establishing / wide | high, 20–40 studs back | area centre | 60–70 | "where are we" |
| Side reveal | player + right·9 + up·3 − forward·5 | reveal spot + up·3 | 60 | "something is there" |
| Close-up | subject front + 4–6 studs, slightly above | subject head | 45–50 | roar, emotion, item |
| Over-the-shoulder | behind player (−forward·9, up·4, right·2.5) | the threat (function) | 75–85 | chase, charge |
| Dutch angle | any + `Roll = 8..15` | — | — | unease, horror |
Time 0 = hard cut (impacts, surprises). 0.3–0.6 s Quad Out = snap-zoom. 1–2 s Sine InOut = calm glide.

## Effect timing
| Beat | Effect |
|---|---|
| Tension (1–2 s) | Letterbox in 0.6 s, Shade 0.35, rumble `Shake(0.15, 1.6, {Frequency = 8, FadeIn = 0.5})`, subtitle |
| Impact | `Shake(1.6, 0.5, {Frequency = 22})` + white Flash 0.35 + `FOVPunch(-10, 0.4)` |
| Roar / threat | `Shake(1.1, 0.9, {Frequency = 18})` + red Flash (peak 0.6) + Shade 0.55 + prop size pop 1.12 → Elastic back |
| Chase | over-shoulder shot FOV 80, growing shake `FadeIn = 1`, prop accelerates (`alpha²`) with bob |
| Out | red Flash + Shade 1 in 0.15 s → remove props → `Release(0.6)` (camera resets while black) |

## Recipes
- **Monster reveal + charge** (`Scenes/TestRat.luau`, ~6 s): tension → spawn (Drop if free height
  ≥ 40, else Rise from the floor with Back Out) → close-up roar → charge over the shoulder →
  blackout → control back. Monster scaled to `min(Scale, (ceiling − 1) / height)`.
- **Join intro** (10–20 s): establishing wide of the map → glide to the goal (exit door, cheese) with
  subtitle "Find the cheese" → glide back behind the player → Release. Play once per player (saved
  flag), skippable.
- **Explainer** (≤ 30 s): show a system in use (a rival, a mode, a pass perk) — shots of the thing
  happening + 2–3 subtitles; never a sales pitch, the purchase prompt comes later in context.
- **Boss / event start** (server-timed): server fires a RemoteEvent with the boss model; every client
  plays the same scene with the real model as `params.Model`; the server waits the scene length
  before the boss becomes active.

## Gotchas
- Scripts that write the camera every frame (FOV-by-distance, custom shake) fight the cutscene:
  they must early-return while `InCutscene`.
- Indoor maps: ceilings are low — measure (`d:FreeHeight`) and scale props; keep camera spots out of
  walls with `d:SafePosition(focus, desired)`.
- Big MeshParts: their facing is the part's LookVector (check against the game's rig), size via
  `Size *= scale`.
- `TweenService` tweens on props are tracked by `d:Tween` and cancelled on Stop; raw tweens are not.
