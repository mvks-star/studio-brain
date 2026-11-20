---
type: source
tags: [snapshot, roblox-ui-motion]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-ui-motion/SKILL.md"
---
> Снимок `rstudio-skills/roblox-ui-motion/SKILL.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]


# Roblox UI Motion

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

UIMotion is a client-side hub (`ReplicatedStorage.Modules.UIMotion`) with five parts:

| Module | Job |
|---|---|
| `Tween` | presets, `Play` with per-object cancellation, ONE shared Heartbeat loop (`Animate`), **layers** |
| `Windows` | windows by name (no "/" paths), groups, Pop / Rise / Fade / None styles, Opened/Closed events |
| `Buttons` | hover / press / click styles for every button in PlayerGui (attribute `HoverStyle`) |
| `Numbers` | animated counters (pop, ticks, colour flash), floating text, progress bars, formats |
| `Effects` | Pop, Punch, Shake, Shine, Flash, Ring, Confetti, Stagger + ambient Spin/Pulse/Wobble/Turntable |
| `Gradient` | live UIGradients: `Scroll` (seamless running colours, rainbow), `Spin` (Rotation), `Sweep` (Offset shine) |
| `Layout` | `AutoFit` — ScrollingFrame CanvasSize always matches its list/grid + padding |

Kit sources: `kit/UIMotion/*.luau` (init + Tween, Effects, Numbers, Buttons, Windows, Gradient, Layout).

## Gradient (any UIGradient, not only rainbow)
```lua
UIMotion.Gradient.Scroll(button.UIGradient, { Colors = "Rainbow", Direction = "Right", Speed = 0.2 })
UIMotion.Gradient.Scroll(label.UIGradient, { Colors = "Rainbow", Direction = "Left", Speed = 0.35 })
UIMotion.Gradient.Spin(ring.UIGradient, { Speed = 90 })              -- deg/s, negative = CCW
UIMotion.Gradient.Sweep(shine.UIGradient, { Direction = "DownRight", Time = 0.8, Pause = 1.5 })
UIMotion.Gradient.Stop(g)                                           -- restores Color/Rotation/Offset
```
- Direction: `Right Left Down Up DownRight UpLeft DownLeft UpRight` or a number (custom angle).
- Rotation on Scroll / Sweep: `Rotation = 30` fixes the stripes' angle; `Spin = 20` (deg/s, negative
  = CCW) keeps turning them while they run — e.g. `Scroll(g, { Colors = "Rainbow", Rotation = 45, Spin = 15 })`.
- Scroll options: `Speed` (cycles/s), `Colors` ("Rainbow" | ColorSequence | list of Color3/"#hex";
  default = the gradient's own colours), `Repeat` (copies of the pattern across the object), `Mirror`
  (A→B→A, used automatically for a ColorSequence whose end colours differ, so there's never a seam).
- Studio attributes on the UIGradient (after `UIMotion.Start()`): `GradientScroll = "Right"`
  (+ `GradientSpeed`, `GradientRepeat`, `GradientColors = "Rainbow"`, `GradientRotation`,
  `GradientSpin` = scroll AND turn), `GradientSpin = 90` alone = only turn,
  `GradientSweep = "Right"` (+ `GradientSpeed` = pass time, `GradientRotation`, `GradientSpin`).
- Why it's cheap:
  - ONE shared Heartbeat for every animated gradient (not one loop/tween per gradient); it
    disconnects itself when nothing is animating.
  - Throttled to `Gradient.FPS` (30) — colour motion looks the same at 30 as at 60, half the work.
  - Hidden objects are skipped entirely (closed window = 0 cost); visibility is re-checked only every
    0.25 s, not every frame.
  - Spin writes one number (`Rotation`), Sweep one Vector2 (`Offset`) — the GPU redraws the gradient,
    no Lua geometry.
  - Scroll rebuilds one ColorSequence of ≤ 20 keypoints (≈ 10 numbers of maths) and skips the write
    when the phase hasn't visibly changed. No extra frames, CanvasGroups, images or tweens.
  - Measured in playtest: ~26 updates/s visible, 0 while hidden. Fine for dozens at once; lower
    `Gradient.FPS` to 15 for big lists. `Always = true` for BillboardGuis in the world.

## Layout.AutoFit
```lua
UIMotion.Layout.AutoFit(scroll, { Margin = 4, Axis = "Y" })        -- returns a disconnect function
UIMotion.Layout.AutoFitPaths(mainGui, { { "ShopFrame", "Scroll" }, { "Inventory", "Body", "List" } })
```
Or set attribute `AutoFit = true` (number = margin px) on the ScrollingFrame. Recomputes from the
layout's `AbsoluteContentSize` + UIPadding (scale padding resolved against the frame's size) whenever
items change or the screen resizes. Use it on every scrolling list instead of hand-set CanvasSize.
Full API, timings and recipes: `reference/motion-guide.md`. Read it before animating anything.

## Install

1. Create ModuleScript `ReplicatedStorage.Modules.UIMotion` from `kit/UIMotion/init.luau` and child
   ModuleScripts `Tween`, `Effects`, `Numbers`, `Buttons`, `Windows`, `Gradient`, `Layout` from the matching files
   (`multi_edit` with className `ModuleScript`, empty `old_string`).
2. Call `UIMotion.Start()` once on the client (from a UI bootstrap module's Init). It attaches button
   effects to every GuiButton in PlayerGui and starts attribute-driven ambient effects.
3. If the game has legacy modules (e.g. `UIManager` with `Toggle/Get/AnimateValue`, a `UIEffects`
   hover module), ASK whether to migrate or keep them as **shims** that forward to UIMotion. Shims:
   keep every old function name, back up the originals to `ServerStorage.UIBackups`, and make
   blocking calls (`Get`) still block (old code relies on that). Never leave two systems both
   attaching hover effects to the same buttons.

## The one rule: layers, not raw UIScale

Every GuiObject gets ONE `UIScale` named `MotionScale`. Its scale is the PRODUCT of named layers
(`Open`, `Hover`, `Press`, `Pop`, `Punch`, `Pulse`, `Charge`, …); rotation = base + SUM of rotation
layers. So a card can pop in while hovered while pulsing — no tween fights, no stuck scales.
- `Tween.Layer(obj, "Scale"|"Rotation", layer, target, how, from?, done?)` animates one layer.
- `Tween.SetLayer(obj, kind, layer, value)` sets it instantly (and cancels its animation).
- Never create your own UIScale or tween `Rotation` directly on objects UIMotion animates.
  Exception: ambient `Spin` writes Rotation directly — don't layer-rotate a spinning sunray.

## Workflow

1. Read the screen's controller and list moments that deserve motion: open, populate, select,
   confirm, success, failure, reward, idle.
2. Pick from the recipes in motion-guide.md (window open stagger, reveal choreography, results
   stagger, counters, celebrate, deny).
3. Mark ambient things with attributes in Studio (`Spin` on sunrays, `Turntable` on 3D previews,
   `Wobble` on stickers, `Pulse` on attention badges) — they run only while visible.
4. Wire the moments in the controller with `Windows.Opened`, `Effects.*`, `Numbers.*`.
5. Before a playtest check that the ScreenGui itself is `Enabled` (a disabled ScreenGui shows nothing and takes no input, so hover tests silently fail).
6. Playtest. Check console, capture mid-animation, and verify invisible things numerically
   (e.g. read a sunray's Rotation twice 0.5 s apart). Drive real buttons with `user_mouse_input`:
   `execute_luau` on the Client has its own module cache, so calling UIMotion from it does not
   touch the game's registry.

## Performance rules

- One Heartbeat for all tweened layers/values, one for confetti, one for ambient effects; each
  disconnects itself when idle.
- Confetti uses a frame pool (≤ 300 frames), FPS-independent drag, and fades out; budget
  ~20–130 pieces per burst by importance.
- Ambient effects re-check visibility every 0.2 s and skip hidden objects (closed windows cost ~0).
- Prefer TweenService (`Tween.Play`) for simple property tweens; use `Animate`/layers for anything
  composited or per-frame.
- Don't animate layout-driven Size/Position inside UIListLayout/UIGridLayout — animate scale layers.

## Feel guidelines

- Durations: hover 0.12–0.16 s, press 0.07 s, release 0.2 s (Back), pop-in 0.35–0.45 s (Back),
  close 0.15–0.2 s (Quad In), counters 0.5–0.8 s (Quart Out), celebrations ≤ 1.5 s.
- Anticipation → action → follow-through: charge/shake before a reveal, burst at the peak, then
  elastic settle and a gentle idle (pulse/spin) so the screen never freezes.
- Stagger lists 0.025–0.06 s per item (cap the total ~0.5 s); reveal results 0.15–0.2 s apart.
- Scale effects by importance (rarity rank → confetti count, shake only Legendary+).
- Everything skippable that lasts > 1 s (click / Space / gamepad A).
- Failure = short shake (0.3 s, 6–7°) + keep state. Success = punch + ring/confetti.

## Частые ошибки (никогда)

Rules from the owner's reviews, format "wrong → right". Add one line per correction.

- (none yet)
