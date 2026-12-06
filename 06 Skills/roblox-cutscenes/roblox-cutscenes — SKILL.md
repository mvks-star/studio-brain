---
type: source
tags: [snapshot, roblox-cutscenes]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-cutscenes/SKILL.md"
---
> Снимок `rstudio-skills/roblox-cutscenes/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-cutscenes]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-cutscenes
description: Roblox cutscene director - builds modular, removable client cutscenes in Roblox Studio with the bundled Cutscene kit (scripted camera shots and fly-throughs that follow moving targets, FOV tweens and punches, camera shake module, cinematic letterbox bars, screen shade/blackout, colour flashes, subtitles, props that spawn/drop/rise/charge, auto cleanup, controls and HUD lock/restore) and part-touch triggers. Use whenever the user asks for a cutscene, intro, cinematic, camera sequence, boss/monster reveal, story or explainer scene, onboarding intro, screen shake, letterbox/black bars, fade to black or flash effect in a Roblox game. Pairs with roblox-game-growth (which onboarding format to pick) and roblox-ui-motion.
---

# Roblox Cutscenes

> **Shared rules (every skill).**
> 1. Priority: the owner's reference → the owner's words → the game's theme → kit defaults. A reference
>    beats everything (colours, strokes, shadows, font, corners, spacing); taste and kit defaults never
>    replace what the reference shows.
> 2. Text: a label gets either a shadow or a UIStroke, never both. Surfaces (buttons, cards, windows) may add a UIShadow for depth.
> 3. No uploads to Roblox (`claude-setup/NO-UPLOADS.md`): prepare files, the owner uploads. Never use usage credits.
> 4. Never write API keys or tokens to files or chat.
> 5. Studio MCP tools and Open Cloud scopes: `claude-setup/tools.md`.
> 6. Shared asset ids (`claude-setup/ASSETS.md`): every icon = placeholder `rbxassetid://121789793513013` until the final-polish pass;
>    text outline = plain UIStroke by default, text shadow only when asked.
> 7. Before finishing, check the "Частые ошибки (никогда)" section at the end of this file.

You are the cutscene director. Every cutscene is a short **scene script** run by the bundled
**Cutscene** kit; the kit owns the camera, screen effects, shake, props and cleanup, so a scene file
only describes WHAT happens and WHEN.

Files in this skill:
- `kit/Cutscene/init.luau` — `Cutscene.Play(name, params)`, `Stop`, `IsPlaying`, `Started/Ended` events.
- `kit/Cutscene/Director.luau` — the API a scene gets (`d`): camera shots, FOV, shake, props, tweens,
  waits, world raycasts (ground, free space, safe camera spots), Release.
- `kit/Cutscene/ScreenFX.luau` — letterbox bars, shade/blackout, flash, subtitle (own ScreenGui).
- `kit/Cutscene/Scenes/TestRat.luau` — worked example (monster reveal + charge).
- `kit/CameraShake.luau` — standalone camera shake (also usable outside cutscenes).
- `kit/CutsceneTriggerHandler.luau` — client module: touch a part → play a scene.
- `reference/scene-recipes.md` — shot language, timings, recipes (reveal, intro, explainer, boss).

## Install (modular — every piece removable)

| Studio location | From |
|---|---|
| `ReplicatedStorage.Modules.CameraShake` (ModuleScript) | `kit/CameraShake.luau` |
| `ReplicatedStorage.Modules.Cutscene` (ModuleScript) + children `Director`, `ScreenFX`, Folder `Scenes` | `kit/Cutscene/*` |
| `StarterPlayerScripts.<client modules folder>.CutsceneTriggerHandler` | `kit/CutsceneTriggerHandler.luau` |

- Match the game's client loader: the trigger is a ModuleScript with `:Init()` (works with the common
  "require every module in Functionality and call Init" bootstrap). If the game uses LocalScripts,
  wrap it: `require(path):Init()`.
- Scripts that also write the camera every frame (FOV/zoom/shake handlers) must pause while
  `LocalPlayer:GetAttribute("InCutscene")` is true — add a 3-line early return to them. Search the
  client for `CurrentCamera`, `FieldOfView`, `CameraOffset` before installing.
- Removal = delete `Modules.Cutscene`, the trigger module, the trigger parts (and `CameraShake` if
  nothing else uses it). The `InCutscene` checks left in other scripts are harmless.
- Install sources with `ScriptEditorService:UpdateSourceAsync` (plain `.Source =` is ignored for
  open scripts); in edit-mode tests `require` a clone of the WHOLE `Modules` child, not a lone module
  (children like `Director` look up `script.Parent`).

## Triggers

A trigger is any BasePart tagged `CutsceneTrigger` or named `CutsceneStart`. Attributes:
`Cutscene` (scene name), `Once` (default true = once per join; set false while testing), and any
other attribute is passed to the scene as `params` (e.g. `SpawnStyle`, `Scale`). Make test triggers
visible (Neon, 0.75 transparency, CanCollide false, CanQuery false); invisible in production.
Other entry points: `Cutscene.Play("Intro")` on join (after the character loads), from a
RemoteEvent (server-timed story beats), or from a quest step.

## Writing a scene

```lua
local Scene = {}
Scene.Options = { HideUI = true, LockControls = true }
function Scene.Run(d, params)
	d.FX:Letterbox(true, 0.6)
	d.FX:Shade(0.35, 0.8)
	d:Shot({ Position = ..., LookAt = ..., FOV = 60, Time = 1.2 })   -- non-blocking
	d:Wait(1.2)
	local prop = d:Prop(asset:Clone())                                   -- auto-destroyed
	d:Tween(prop, 0.55, { CFrame = landing }, "Quad", "In"); d:Wait(0.55)
	d:Shake(1.6, 0.5, { Frequency = 22 }); d.FX:Flash(Color3.new(1, 1, 1), 0.35); d:FOVPunch(-10)
	d:Release(0.6)                                                       -- give control back
end
return Scene
```
- Build every position RELATIVE to the player and measured space (`d:Ground`, `d:OpenDirection`,
  `d:FreeHeight`, `d:SafePosition`) — never hard-code world coordinates; the same scene must work
  in a cramped lobby and on an open map (TestRat scales the monster to the ceiling and chooses
  Drop vs Rise by free height).
- Camera positions may be functions → the shot follows moving things (`LookAt = function() return rat.Position end`).
- Props are client-only visuals (Anchored, CanCollide/CanTouch/CanQuery false). Anything that must
  affect gameplay (damage, rewards, doors) is done by the server, not by the cutscene.
- The kit always restores camera type, FOV, CameraSubject, controls, hidden ScreenGuis and core
  GUIs — on normal end, on error, on `Cutscene.Stop()` and on death.

## Rules (see reference/scene-recipes.md for timings)

- Player must be back in control within ~30 s of joining; most scenes 5–15 s. Skippable after the
  first view in production (`Once`, or a saved flag), never on every rejoin.
- One idea per scene: tension → reveal → reaction → release. Cut on impacts, glide between calm shots.
- Effects support the beat, they don't replace it: one big flash/shake per scene at the peak,
  small rumble before it. Respect a "camera shake" setting (`CameraShake.Enabled = false`).
- Subtitles short and big (≤ 5 words), Gotham Heavy white with black outline.
- Track it like onboarding: funnel steps `CutsceneStart` → `CutsceneEnd`/`CutsceneSkipped` →
  first action (roblox-game-growth).

## Verify (you can't watch it)

Play-test with a temporary LocalScript + RemoteEvent probe that teleports the character onto the
trigger and samples every 0.4 s: `InCutscene`, `CameraType`, `FieldOfView`, `CutsceneFX.TopBar`
height, shade alpha, prop position + distance to the player, HUD Enabled. Then check controls
(`PlayerModule:GetControls().activeController.enabled` true → false → true) and walk distance with
`Humanoid:MoveTo` before/after (scripted `Humanoid:Move` is overwritten by the control module every
frame, so it always reads 0). Print probe results from the server script and read them with `get_console_output` — `execute_luau`
may drop return values. Delete the probe afterwards.

## Частые ошибки (никогда)

Rules from the owner's reviews, format "wrong → right". Add one line per correction.

- (none yet)
