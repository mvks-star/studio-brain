---
type: source
tags: [snapshot, roblox-build-fx]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-build-fx/SKILL.md"
---
> Снимок `rstudio-skills/roblox-build-fx/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-build-fx]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-build-fx
description: Roblox "build it piece by piece" effects with the bundled Assembler module - when a player buys/unlocks something (tycoon buttons, plot upgrades, placed furniture, rebuilt structures) its parts assemble like Lego: burst-and-snap, drop from the sky with bounce, rise from the ground, pop/grow, white flash-in, spiral, slide-in, plus finish effects (shake, squash pulse, white flash, dust puff). Optimised (one Heartbeat, BulkMoveTo) and restores every part exactly. Use whenever the user asks for a build/assemble/unlock/purchase reveal animation for 3D models, tycoon build effects, or a replacement for a ButtonService-style scatter tween.
---

# Roblox Build FX (Assembler)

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

Files:
- `kit/Assembler/init.luau` — `Assembler.Build(target, options)`, `Assembler.Hide(target)`, handle `:Cancel()` / `.Done`.
- `kit/Assembler/Styles.luau` — build styles: Lego, Drop, Rise, Pop, Flash, Spiral, Slide.
- `kit/Assembler/Finish.luau` — finish effects: Shake, Pulse, Flash, Puff.
- `kit/BuildTestClient.luau` — test LocalScript: touch pads that each build a model with one style.

## Install
`ReplicatedStorage.Assembler` (ModuleScript = init) with children `Styles` and `Finish`. Install
sources with `ScriptEditorService:UpdateSourceAsync`. Removal = delete that one module.

## Use
```lua
local Assembler = require(ReplicatedStorage.Assembler)
Assembler.Hide(model)                 -- while not bought (keeps original transparency/collision)
Assembler.Build(model, {
	Style = "Drop",                   -- Lego | Drop | Rise | Pop | Flash | Spiral | Slide
	Order = "Bottom",                 -- Bottom | Top | Random | Center | Side (default per style)
	Speed = 1, Spread = 1.2,          -- speed multiplier, stagger window in seconds
	Finish = { "Puff", "Shake" },     -- Shake | Pulse | Flash | Puff
	OnDone = function(model) end,
})
```
- Target = Model, Folder or BasePart. Decals/Textures, Guis, Lights, particles, beams, trails are
  hidden during the build and restored after.
- Run on the CLIENT (server would replicate every frame). Typical tycoon: server marks the item bought
  (attribute / remote), each client plays `Build` on its own view; late joiners just see it built.
- Don't combine `Shake` and `Pulse` — both move the whole build.
- New style: add `Styles.Name = { Order, Spread, Setup = function(r, info, i, n) ... end }` setting
  `r.From`, `r.Time`, `r.Ease`, `r.Direction`, optional `r.FromScale`, `r.Mid` + `r.MidShare`, `r.Flash`.
  New finisher: `Finish.Name(records, info)` — move parts, then restore `r.CFrame`/`r.Size`.

## Performance
One Heartbeat connection for all running builds (disconnected when idle), one
`workspace:BulkMoveTo` per frame, Size written only for scaling styles, parts anchored and
non-colliding during flight, all original properties restored at the end.

## Test setup (what the kit's test expects)
- `ReplicatedStorage.BuildTestModel`: a Model with `WorldPivot` at its bottom centre.
- `Workspace.BuildTest`: pads (non-colliding neon Parts) with attributes `Style`, `Finish` ("Puff, Shake"),
  optional `Order`, and `Spot` (CFrame where the build appears).
- `BuildTestClient` in StarterPlayerScripts. It hooks `ChildAdded`, because with StreamingEnabled
  the pads stream in after the script starts.
- Verify numerically: after the build, compare every part with a fresh clone pivoted to the same
  spot (position, size, material, transparency, anchored). It should be exact (verified: 7 styles, 48 parts, error 0).

## Частые ошибки (никогда)

Rules from the owner's reviews, format "wrong → right". Add one line per correction.

- (none yet)
