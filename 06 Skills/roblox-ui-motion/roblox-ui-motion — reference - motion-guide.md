---
type: source
tags: [snapshot, roblox-ui-motion]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/reference/motion-guide.md"
---
> Снимок `rstudio-skills/roblox-ui-motion/reference/motion-guide.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

# UIMotion guide

```lua
local UIMotion = require(ReplicatedStorage.Modules.UIMotion)
local Tween, Effects, Numbers, Windows = UIMotion.Tween, UIMotion.Effects, UIMotion.Numbers, UIMotion.Windows
UIMotion.Start() -- once on the client (idempotent)
```

## Tween
- Presets (`how` anywhere): `Snap` .12 Quad · `Smooth` .25 Quad · `Pop` .35 Back · `Spring` .5 Back ·
  `Elastic` .7 Elastic · `Fade` .2 Quad · `Slow` .6 Sine InOut · `Linear` .3 · `In` .18 Quad In.
  Also a TweenInfo, a number (seconds, Smooth) or `{Time, Style, Direction, Repeat, Reverse, Delay}`.
- `Tween.Play(obj, goal, how?, key?) -> Tween` — a new tween with the same key (default: goal property
  names) cancels the previous one on that object.
- `Tween.Stop(obj, key?)`, `Tween.Wait(tween)`.
- `Tween.Animate(duration, how, update(alpha), done?, delay?) -> {Cancel}` — custom per-frame
  animation on the shared loop; alpha is already eased (Back/Elastic overshoot > 1).
- Layers: `Tween.Layer(obj, "Scale"|"Rotation", name, target, how, from?, done?)`,
  `Tween.SetLayer`, `Tween.GetLayer`, `Tween.SetBaseRotation(obj, deg)` (for objects designed tilted).
  Layer names in use: Open (windows), Hover, Press (buttons), Pop, Punch, Pulse, Tick, Charge,
  Reveal, Shake, Wobble, Tilt, Spin, Wiggle, Swap, Toggle. Reuse a name only for the same job.

## Windows
- Lookup by name, in order: `Register(name, frame, opts)` → `Alias(old, new)` → attribute
  `UIWindow = name` anywhere in PlayerGui (UIKit.Panel sets it) → direct child of any ScreenGui.
- Options (or attributes `WindowGroup` / `WindowStyle` on the frame):
  `Group = "Main"` (one open window per group; opening closes the previous) or `"None"`;
  `Style = "Pop" | "Rise" | "Fade" (CanvasGroup) | "None"`.
- `Open(name, opts?)`, `Close(name)`, `Toggle(name, force?)`, `CloseAll(group?)`, `IsOpen(name)`,
  `Get(name)` (non-blocking), `SetOpen(frame, open)` (anonymous frames).
- `Windows.Opened:Connect(function(name, frame) ... end)` — run the window's populate animation here.
- Visible windows that were never opened through `Open` (HUD) are not group members, so opening a
  Main window never hides the HUD.

## Buttons
Auto-attached to every TextButton/ImageButton in PlayerGui (and ones added later).
`HoverStyle = "Bounce,Shine"` attribute or `HoverStyle_<Name>` tags; `Scale = false` disables;
`HoverIcon = "Icon"` names the icon child; `Disabled = true` → no hover grow, press = shake.
UIKit buttons without HoverStyle get `Default,Shine,Punch`.
| Style | Kind | Effect |
|---|---|---|
| Default | size | hover 1.06 (Back .16), press 0.92, release Back .22 |
| Bounce | size | elastic hover 1.10, press 0.86 |
| Pulse | size | breathes while hovered |
| NoScale | size | no size change |
| Shine | extra | gloss ImageLabel (`rbxassetid://112589768271794`) sweeps left → right on hover and fades; works on any button |
| Glow | extra | inner highlight brightens |
| Tilt | extra | −4° on hover |
| Punch | extra | springy bump after click |
| Ripple | extra | ring from the click point (inside BG) |
| IconSpin / IconWiggle / IconPop | extra | icon child animation |
New style: `Buttons.RegisterStyle(name, {Kind="Scale"|"Extra", Enter, Leave, Press, Release, Click(ctx, screenPos)})`.
Hit-box pattern: invisible full-size `Hit` button with `Scale=false`; animate the card in the controller.

## Numbers
- `Numbers.Count(label, value, {Duration=.6, Format="Commas"|"Short"|"Time"|"Plain"|fn, Prefix, Suffix,
  Template='Cash: <font color="#7CFF4F">%s</font>', Pop=true, Ticks, Flash={Gain,Loss,Neutral}, Instant})`
  — first call renders instantly; later calls count from the stored value (attribute `MotionValue`),
  punch the label (bigger on gain), optional tick bumps and colour flash.
- `Numbers.Float(container, "+$500", {Position=UDim2|Vector2|GuiObject, Color, Gradient, Size=.07, Rise=.12, Time=1})`.
- `Numbers.Progress(bar, alpha, {Time=.5, Text, Pop})` — animates a UIKit.ProgressBar fill (Back ease).
- `Numbers.Format.Commas/Short/Time/Plain` — 12,345 · 1.23K/4.5M/2B · 1:05 / 1:02:03.

## Effects
One-shots: `Pop(obj, delay?, from=0)` · `Punch(obj, amount=.15, time=.28)` · `Shake(obj, time=.4, deg=8)` ·
`Shine(obj)` (ImageLabel slash in a ShineClip child, any element) · `Flash(container, color, time)` ·
`Ring(container, position, {Color, Size=.8, Time=.55, Thickness})` ·
`Confetti(container, position, {Count=40, Colors, Speed={.6,1.4}, Spread=360, Direction=-90, Gravity=1.6, Life={1.1,1.9}, Size={.012,.022}, Drag=.985})` ·
`Stagger(list, interval, fn(item, index))`.
Speeds/sizes are fractions of the container height, so bursts look the same on every screen.
Positions accept UDim2 (inside container), Vector2 (screen px) or a GuiObject (its centre).
Ambient (only while visible): `Spin(obj, deg/s)`, `Pulse(obj, amount)`, `Wobble(obj, deg)`,
`Turntable(viewport, deg/s)`, `Stop(obj, field?)` — or attributes `Spin`, `Pulse`, `Wobble`, `Turntable`.

## Recipes

### Window populate (on `Windows.Opened`)
```lua
for i, column in columns do
  Effects.Pop(column, 0.08 + i * 0.08, 0.7)                 -- columns
  for r, row in rows[i] do Effects.Pop(row, 0.2 + i*0.08 + r*0.035, 0.3) end
  for b, button in buttons[i] do Effects.Pop(button, 0.38 + i*0.08 + b*0.06, 0.4) end
end
```

### Grid / tab switch
`Effects.Pop(card, math.min(index - 1, 16) * 0.025, 0)` for visible cards in layout order; punch the
tab button; reset CanvasPosition.

### Selection
Punch the clicked card (0.1); details preview `Pop(preview, 0, 0.75)` + `Tween.Layer(preview,
"Rotation", "Swap", 0, "Elastic", -8)`; `Punch(nameLabel, 0.12)`; level pips `Pop(pip, 0.12 + i*0.07, 0.3)`.

### Gacha / crate reveal (single)
1. Hide the shop window, show the overlay, fade the dimmer 1 → 0.25, `Pop(crateView, 0, 0.2)`.
2. Charge 1.3 s (skippable): every frame `SetLayer(crate, "Rotation", "Charge", rand * (2 + 12p²))`
   and `SetLayer(crate, "Scale", "Charge", 1 + 0.25p + sin(t*32)*0.025p)`; a white `Ring` every 0.32 s
   growing with p. Reset both layers after.
3. Burst: hide crate, `Flash(overlay, rarityColor:Lerp(white, .6), .55)`, `Ring(stage, card,
   {Color=rarity, Size=1.4, Thickness=10})`, `Confetti(overlay, card, {Count = {18,26,40,60,90,130}[rank]})`.
   Legendary+: `Shake(stage, .5, 3)` + a second confetti wave from the top (Direction 90, Spread 80,
   low speed, long life).
4. Reveal: back + front sunrays (opposite Spin) `Pop`; card `Pop(card, 0, 0.2)` + rotation layer
   `-16 → 0` Elastic; heading/category/pill/buttons `Pop` at .1/.2/.3/.42/.5 s; after .8 s
   `Pulse(card, .025)` idle. Stop the pulse when closing.
5. Use a token (incremented on every open/close) so a skipped/closed reveal never finishes late.

### Multi results
Hide all slot parts with `SetLayer(part, "Scale", "Pop", 0)` first, then `Stagger(slots, 0.18, ...)`:
card Pop (delay .25) + alternating ±14° elastic rotation, pill/category Pop, ring per card, confetti
+ rays only for Epic+. Buttons pop after the last card; refunds float up with `Numbers.Float`.

### Results screen (measured: asurauiux, see SKILL.md timings)
1. Background wipes over the screen 0-0.2 s (dimmer + themed panel), top/bottom bars slide in.
2. Title: `Pop` from scale ≈2.5 with a rotation layer `-8 → 0` (Back), ≈0.27 s, settles at the top.
3. Rows: `Stagger(rows, 0.134, ...)` sliding in from the left with a short blur/fade; values already set.
4. Pause ≈0.7 s, then the main result (rank / reward) slams in last: scale ≈2 → 1 with tilt, rows shift down.
5. Continue button slides up ≈0.5 s after the rank. Exit: fade the whole screen ≈0.26 s.

### Egg hatch (measured: RoDepot)
Eggs in front of the camera wobble with growing amplitude ≈1.7 s (skippable) → squash to ≈0.5 → jump
to ≈1.3 → white silhouette of the pet (`Flash`) → full colour + rarity ring. Total ≈2.5 s.

### Currency counter
`Numbers.Count(label, cash, {Template=..., Prefix="$", Format="Commas", Flash={Loss=red, Gain=green}})`
on every attribute change; `Instant=true` for the first render.

### Celebrate / deny
Success: `Confetti(window, button, {Count=30, Spread=120, Speed={.35,.85}})`, `Ring` around the
item, `Punch(button, .15)`, `Pop(badge, 0, 0)`. Deny: `Shake(button, .35, 7)` + `Punch(relevant
label, .12)`; never hide or move the button.

## Gotchas
- Roblox ignores `ClipsDescendants` on rotated UI. Anything rotated by a layer (Tilt, Shake, Swap,
  Wobble, Charge) must not rely on a clipping Frame: UIKit studs are tiled (no clip needed) and
  oversized decor lives in a CanvasGroup BG (`UIKit.FinalizeStuds` / `UIKit.FitClip` set this up).
  Shine is an ImageLabel slash inside an element-sized clip; Ripple shrinks when BG isn't a
  CanvasGroup.
- `Effects.Shine` adds a `ShineClip` child (clipped, corners copied) with the slash image `Effects.ShineImage`.
- Ambient attributes are read when an object is first seen; changing the attribute later updates
  it, but adding a brand-new attribute to an already-tracked-free object needs `Effects.Spin(...)`.
- Don't put rotation layers on objects with ambient `Spin`.
- `Windows.Get` doesn't wait; legacy shims that must block should poll it with a timeout.
- Viewport cameras: frame them at runtime (Studio-built CurrentCamera refs can be lost).
