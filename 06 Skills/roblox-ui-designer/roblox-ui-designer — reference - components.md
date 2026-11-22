---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-11-22
source: "rstudio-skills/roblox-ui-designer/reference/components.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/components.md` (2026-11-22). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Components (UIKit API + anatomy)

All builders take a `spec` table; common keys: `Name, Size, Position, AnchorPoint (default 0.5,0.5),
LayoutOrder, ZIndex, Parent` — honoured by every builder below (Panel, Card, Inset, rows, Badge,
Sunray, HUDTile, BoostIcon, Toast, ScrollGrid, TabBar since 2026-11-15). Every `Color`/`Gradient`
key takes a colour spec (design-system.md). Runnable screens built from these: `recipes/`.
Load in edit mode with (in a game the kit lives at `ReplicatedStorage.Modules.UIKit`; for a
throwaway test build any ModuleScript works, e.g. `game.CoreGui.UIKit` — always require a clone):

```lua
local K = require(game.ReplicatedStorage.Modules.UIKit:Clone())
K.SetTheme("Studs") -- or "Bright" / a library theme name / custom table, BEFORE building
```

## Themes, fonts, assets, decor
- `K.DefineTheme(name, base?, overrides?)` — deep-merges `overrides` over `base` (theme name or
  table, default `"Studs"`), registers its `Colors`, validates, stores it in `K.Themes[name]`,
  returns it. Arrays (`Decor`, colour stops) replace, tables merge.
- `K.SetTheme(nameOrTable)` — name: `K.Themes`, then a ModuleScript `name` in the `Themes` folder
  under UIKit (plain table `{ Base = "Studs", ... }`, see `../themes/README.md`). Unknown name:
  warning, current theme kept. Table: no merge with a base (a `Base` key is ignored), its `Colors`
  are registered, missing Roles / Body / Insets are filled from Studs with a warning, an invalid
  Outline is replaced by Black. Returns the active theme. For a table that should start from a
  base, use `K.DefineTheme(name, base, table)` and then `K.SetTheme(name)`.
- `K.Font(weight="Heavy")` — Font in the theme's `Fonts.Family`; weight = a name ("Heavy" |
  "ExtraBold" | "Bold" | "Medium" | any `Enum.FontWeight` name) or an `Enum.FontWeight` item.
- `K.Asset(key)` — the theme's `Assets[key]`, else `K.Assets[key]` (warns if neither).
- `K.Shadow(label, {Offset=0.18, Spread=0.08, Color, Transparency=0, Blur=0})` — adds a `UIShadow`
  "Shadow" (Text mode; downward offset and spread as fractions of label height, Spread =
  `UDim2.new(0, 0, spread, 0)`). Warns once and returns nil if UIShadow is unavailable.
- `K.StripShadows(root) → number` — destroys every UIShadow named "Shadow" under root (a screen
  that drops the shadow), returns how many.
- `K.Decor(target, slot)` — adds the theme's image decor for a slot (PanelTop | PanelCorner |
  PanelBody | HeaderOverlay | ButtonOverlay | CardOverlay) as `Decor_<Slot>` ImageLabels and
  returns them. Panel, Button and Card call it themselves. Entry keys incl. `ScaleType`
  (Stretch | Slice | Tile | Fit | Crop) and `SliceScale` (default 1, Slice only); full table in
  `../themes/README.md`.

## Low-level helpers (public, used by the builders)
- `K.new(className, props?, children?)` — instance factory; GuiObjects get no border, transparent
  background, centred anchor, TextScaled Heavy white text, `ScaleType Fit` images.
- `K.Gradient(obj, spec, rotation=90, transparencySeq?)`, `K.Stroke(obj, thickness, color=black,
  transparency=0, position="Outer", join=Round)` (ScaledSize, Contextual).
- `K.Bevel(obj, thickness=0.08, join?, colorSpec?)` — outer outline + inner white highlight; on a
  text object the strokes go on a child `Container`. Sets attribute `TintedOutline` in Tinted themes.
- `K.Studs(obj, transparency=0)` — `BG` frame + `Studs` image (nil when the theme has `Studs = false`).
- `K.TileStuds(image, tilePx, ownerPx)`, `K.FitClip(bg)` — what FinalizeStuds runs (below).
- `K.Corner(obj, kind)` — theme UICorner ("Panel" | "Box" | "Button" | "Pill" | "Tile"), nil when square.
- `K.LightColor(spec="Primary", amount=0.25)` → Color3: the ramp's middle stop lightened toward white (the
  equipped outline; recipes/DailyRewards uses it for the "today" outline).
- `K.Ramp(base, light=0.38, dark=0.32)`, `K.Sequence(spec)` → ColorSequence; `K.OutlineColor(spec)` →
  black, or the tinted edge in Tinted themes; `K.RegisterColors{Name = stops}`.

## Panel (window shell)
`K.Panel{Name, Title, Color="Header", Icon? | IconGlyph?, Size, Aspect=1.61, HeaderHeight=0.138, Closable=true, Margin=0.022, Slash=true, BodyTransparency?, Visible=false, ZIndex=1}`
→ `{Frame, Header, Title, Icon, Close, Body}`. Sets attribute `UIWindow = Name` (UIMotion.Windows finds it).
`BodyTransparency` overrides the theme's `Body.Transparency` for this panel: a popup over another
window uses 0.12 (the Studs body is black @ 0.5, so the window behind would show through).
```
Frame  theme body colour, strokes (inner white .007 @.75, outer .008), UIAspectRatioConstraint, UICorner (Bright)
├ Header  full width, top, gradient, bevel, BG(studs) + Slash
│ ├ Icon    optional, 1.15× header height, left
│ ├ Title   left aligned after the icon, 55% header height, Heavy, outline .08, max 48
│ ├ CloseBtn  square, right edge, Danger colour, glyph "X", HoverStyle "Bounce,Tilt"
│ └ Decor_HeaderOverlay  theme decor, if any
├ BodyDecor  holder Frame for PanelBody decor, behind Body's content (only when the theme has a PanelBody entry; full-size images get the window's corner radius)
├ Body   area under header with UIPadding = Margin → put content here (no decor inside: layouts are safe)
└ Decor_PanelTop / Decor_PanelCorner  theme decor, if any
```
Header extras (currency pill, Skip / REROLL button): anchor (1, 0.5) at x 0.905 of the header — the
CloseBtn spans 0.914–1 at Aspect 1.61; it is one header height wide, so on narrower panels use
`1 - p.Close.Size.X.Scale - 0.01` — and narrow `Title` (e.g. `Size = UDim2.new(0.45, 0, ...)`) so it can't reach them.

## Button
`K.Button{Name, Text, Subtext?, Color="Primary", Glyph? | Icon?, Bevel=0.08, Max=32, TextScale=0.6, Studs=true, HoverStyle?}`
```
TextButton  white bg + gradient, Text="" (label is a child), attributes UIKitButton, UIKitColor
├ Container  strokes: Highlight (inner) + Outline (outer)   (+ UICorner copy in Bright)
├ BG         plain Frame with the Studs image (UICorner copied when rounded); CanvasGroup only via FitClip if decor sticks out; absent when theme Studs = false
├ Title      Heavy, outline .11 (Subtext variant: Title y .36 h .46, Subtext y .75 h .32)
├ Icon       Glyph variant: single symbol; Icon variant: image left + left-aligned Title
└ Decor_ButtonOverlay  theme decor, if any (last child)
```
UIKit sets the `HoverStyle` attribute only when the spec has one; UIMotion.Buttons gives buttons
without it (attribute `UIKitButton`) "Default,Shine,Punch". `Studs = false` for small buttons (tabs,
row / price buttons, pills): the default stays `true` for compatibility.

## Text / FancyText / Sticker
`K.Text{Text, Weight="Heavy"|"ExtraBold"|"Bold", Max=32, Min=1, Stroke=0.1|false, StrokeColor, Color, Transparency=0, Gradient, GradientRotation=90, AlignX, AlignY, Wrapped=true, RichText=false, Rotation, Class="TextLabel", Shadow, ShadowRole}`
(`GradientRotation` sets the text UIGradient's Rotation: 0 for a horizontal `TextRainbow`; FancyText / Sticker pass it through.)
(`Class = "TextBox"` makes an input field; there is no separate input builder.)
Unset `Stroke` / `StrokeColor` / `Color` come from the theme's `Text`. `Shadow = true | table`
forces a downward shadow (table keys as `K.Shadow`, over the theme's `Text.Shadow`), `false` turns
it off; otherwise `ShadowRole` ("Header" | "Button" | "Pill") gives one only when the theme lists
that role. Panel titles, button and pill labels pass their role.
`K.FancyText{... Gradient="TextGold", Stroke=0.14, Max=64}` — gradient fill + dark tinted outline (headlines, prices, timers).
`K.Sticker{Text, Gradient="TextPink", Rotation=-12, ZIndex=6, Max=40}` — tilted promo text ("OP", "OP DEAL", "67% Off!"); give it attribute `Wobble = 4` for life.
RichText works with outlines: `'Cash: <font color="#7CFF4F">$1,000</font>'`.

## Inset / Surface
`K.Inset{Style="Dark"|"Light"|"Solid", Stroke=0.015}` — wells, toolbars, list rows, side panels (theme colours).
The 0.015 default suits big frames (side / details panels, ~250 px and up); small wells, pills and
bars pass `Stroke = 0.03` (ListRow / StatRow / AvatarRow / icon wells / TabBar do it themselves).
`K.Surface{Color="Secondary", Bevel=0.03, Studs=true, Rotation=90}` — coloured box: promo banner, gamepass card, coloured strip. On a surface over ~250 px pass about half the bevel (0.015).

## Pill (tag) / Badge
`K.Pill{Text, Color="Primary", Size, Rotation, Max=20, Bevel=0.07, ZIndex=4}` — "NEW!", "EQUIPPED", "↑ UPGRADE I", "+$600". No studs. Recolour with `K.SetColor(pill, "Upgrade")`, text at `pill.Title.Text`.
`K.Badge{Text="!", Color="Red", Size=0.45, Position=(0.8, 0.24), Rotation=12, ZIndex=parent+5}` — round tilted "!" (`WarningLabel`) on a HUD tile or button; attribute `Wobble` for life.

## Card (item tile)
`K.Card{Name="Template", Rarity="Common", Title, Image, Stroke=0.025, Size, Position, AnchorPoint, LayoutOrder}` (unknown rarity: warning, Common; `Stroke` = tile Highlight / Outline thickness, 0.015 on a big preview card)
```
Card (transparent)          attribute Rarity
├ Tile  rarity gradient, strokes Highlight/Outline, BG(studs + Shine)
│ ├ Icon (ImageLabel)  ├ Glyph (TextLabel, emoji)  ├ Viewport (ViewportFrame)
│ ├ RarityLabel (y .775, rarity text gradient)  ├ NameLabel (y .90)
│ ├ Lock (Frame, black@.45, ZIndex 5) — hidden
│ │ ├ UICorner (rounded themes only)
│ │ ├ Fill (UIGradient: Cover = theme Lock.Color, Secret = Lock.SecretColor; disabled on Veil)
│ │ ├ Mark ("?" label) — hidden; Secret shows it big (0.55 of the tile height, centred, Max 120)
│ │ ├ Icon (lock image, K.Asset("Lock"), UIAspectRatioConstraint 1; Veil: badge 0.3 of tile width at (.84, .16); hidden on Secret)
│ │ └ Requirement (label, Veil: rarity-word slot y .775) — hidden
│ └ Decor_CardOverlay — theme decor, if any (ZIndex 1: above gradient/studs, below icon and labels)
├ EquippedPill (top, Primary) — hidden, LEGACY (kept for old controllers; use SetEquipped)
├ LevelPill (top-left, Upgrade) — hidden
├ Select (white outer outline, ZIndex 8) — hidden
└ Equipped (round Primary badge + Check image, 0.34 of card width RelativeXX, centre (0.9, 0.1), UICorner 0.5, bevel 0.08, ZIndex 9) — hidden
```
`K.SetEquipped(card, equipped)` — true: Select shown with its stroke in a light Primary (the
role ramp's middle stop, 25% lighter: #6DFF40 in Studs) + the `Equipped` badge; false: badge hidden,
stroke back to white, Select hidden again only if SetEquipped showed it. Attribute `Equipped`.
Locked and equipped never stack: SetLocked(card, true) unequips; SetEquipped on a locked card warns
and does nothing (the lock badge sits at (0.84, 0.16), the equipped badge at (0.9, 0.1)).
`K.SetLocked(card, locked, {Style, Text, Color})` — three styles:
- "Veil" (default from theme `Lock.Style`) = visible but locked: black @ 0.45 — the reward stays
  readable, dimmed — lock badge 0.3 of the tile width (square, `RelativeXX`) centred at (0.84, 0.16),
  `Text` at the rarity-word slot (0.5, 0.775) with the RarityLabel hidden meanwhile (restored on unlock).
- "Secret" = not discovered yet (collection index): opaque neutral fill in `Color` (default theme
  `Lock.SecretColor`, a slate `"#3B4A66"` ramp), NO lock icon, big "?" Mark (0.55 of the tile height,
  centred; at y 0.42 when there is a `Text`), item icon / glyph / viewport, name and rarity word hidden,
  tile outline tinted to the fill (all restored on unlock). `Text` optional at (0.5, 0.8).
- "Cover" = opaque colour block (explicit / legacy): fill in `Color` (default theme `Lock.Color`, now
  the neutral `"Dark"` ramp — it was `"Danger"` until 2026-11-15, whose red read as an error), lock 0.6
  at (0.5, 0.4), requirement at (0.5, 0.8).
Sets attributes `Locked`, `LockStyle` (and `LockHidRarity`, `LockHidParts`, `LockShowedMark`,
`LockOutlineColor` while it hides or changes something).
`K.SetLocked(card, false)` hides the lock and resets it to the Veil look. Cards built by an older UIKit (no Icon / Requirement) warn; their Icon gets the aspect constraint.
UIKit does not make cards clickable and creates no `Hit` button. Recommended in the controller: add
a transparent TextButton `Hit` on top yourself, attribute `Scale = false`, and animate the card
itself (Hover layer + Shine).

## Rows (reference pack)
- `K.ListRow{Title, Description, Icon|Glyph, RayColor, Rays=true, Buttons={{Text,Subtext,Color,Icon,Studs},...}, Aspect=4.4, ButtonsWidth=0.26, Style="Solid"}` — shop / offer row: icon well with slow rays, title + muted description (Bold, outline 0.12, max 20), stacked buttons right (pass `Studs = false` in each button spec).
- `K.StatRow{Icon|Glyph, Label, Value, Aspect=6}` — stats / leaderboard line.
- `K.AvatarRow{DisplayName, Username, Image, Button={Text="Gift", Color="Info"} | false, Aspect=5.2}` — player lists (gift, invite, trade).
Rows carry their own UIAspectRatioConstraint — put them in a UIListLayout and size them by width.

## ProgressBar
`K.ProgressBar{Fill=0..1, Color="Primary", Text, Icon (round badge on the left), TrackColor (Color3, e.g. `Color3.fromHex("#5A3A1A")`), Bevel=0.08, Max=24}`
Children `Fill`, `Label`. Instant: `K.SetProgress(bar, alpha, text)`; animated: `UIMotion.Numbers.Progress`.
```
Progress  CanvasGroup (the track): theme track colour @0.1, UICorner Pill, UIStroke "Outline" Outer, LineJoinMode Round
├ Fill    any Frame: gradient, same UICorner, inner white "Highlight" stroke; Size.X = progress
└ Label   centred text
<Name>Badge  optional round icon, a SIBLING of the track (left edge), so the CanvasGroup can't clip it
```
**Rule for every rounded progress bar (owner, 2026-11-22), also when you build one by hand:**
- The bar itself (the parent of Fill) is a **CanvasGroup**, not a Frame. A CanvasGroup clips its
  children to its rounded shape, so Fill never pokes out of the corners at small values (4%) or
  at 100%, and the bar keeps a perfect pill shape. Fill inside can be any plain Frame.
- The track's strokes on a rounded bar use **`LineJoinMode.Round`**. `K.Inset` strokes are Miter
  (made for square wells): don't build a rounded bar from `K.Inset`, or switch its strokes to Round.
- Anything that must stick out of the bar (an icon badge, a "+50" pop) goes **outside** the
  CanvasGroup, because the CanvasGroup clips everything inside it.
- Reference build: Cheese Horror `StarterGui.LikeGoalBoard.Root.Progress`.

## HUD pieces
- `K.HUDTile{Text, Icon|Glyph, Color="Info", HoverStyle="Bounce,IconWiggle"}` — square menu tile (Store / Quests / Config).
- `K.BoostIcon{Icon|Glyph, Count="X2", Timer="14m 59s"}` — active boost with multiplier / timer.
  Both labels hang outside the square (Count to x 1.08, Timer 1.5 wide below it): keep ~0.03 of the
  screen width free on its right, or the screen edge clips them.
- `K.Toast{Title="NEW ITEM", Subtitle, Hint, Gradient="TextPurple", ZIndex=10}` — announcement strip with faded edges and a `Viewport` slot, centred where you put it; no timer (the controller dismisses it). `Hint` defaults to "(click anywhere to continue)" — pass `Hint = false` for notifications that are not click-to-dismiss.

## ScrollGrid / TabBar / Sunray / Dimmer
- `K.ScrollGrid{Columns=5, CellAspect=1, Gap=0.02}` — AutomaticCanvasSize Y, side padding 0.012 so
  outer strokes aren't clipped (top 6 px / bottom 8 px / row gap 8 px stay pixels for the same
  reason). `CellAspect` (cell W/H) works: the UIAspectRatioConstraint sits under the UIGridLayout,
  which applies it to every cell (verified 2026-11-15). Cells fill the width;
  `VerticalScrollBarInset = ScrollBar` narrows them only while the bar shows. Keep it transparent
  when the cells are cards. Rows that must fit without a scrollbar: grid height (px) ≥ rows × cell
  height + (rows − 1) × 8 px gaps + 14 px pads (6 top + 8 bottom); a 2 px shortfall already shows a stray
  bar (recipes/Inventory: 3 rows need h 0.89 of the body; 0.86 overflowed by 2 px, 0.87 by 4 px in Grunge). The kit does not
  hide the bar by itself.
- `K.TabBar{Tabs={{Name, Text, Color="Secondary"}, ...}}` — Light inset + buttons (with studs: strip them, see SKILL.md). Runtime `K.SetTabSelected(btn, selected)`: selected = its `TabColor` attribute, others Disabled, and recolours the Title text (theme `Surfaces.TabTextOff` when off).
  The selected colour must differ from Disabled (grey in Studs / Bright): a grey or near-grey tab colour
  makes the selected tab invisible. Use `"Secondary"` or the window's accent; the kit warns once per
  theme + colour when a tab colour resolves to (nearly) the Disabled ramp.
- `K.Sunray{Color (Color3), Transparency=0.2, Size=UDim2.fromScale(1.4, 1.4), Spin=20}` — `Size` is a UDim2 (a number `n` is accepted as `fromScale(n, n)` since 2026-11-15; older kits error on it). Attribute `Spin` makes UIMotion rotate it while visible; keep it square (aspect constraint 1 or `SizeConstraint = RelativeXX`).
- `K.Dimmer(parent, transparency?, zIndex?) → Frame` (defaults 0.35 / 0) — full-screen black Frame
  "Dimmer" for modals, `Active` (swallows clicks).
  With `ZIndexBehavior.Sibling` the default 0 draws UNDER the HUD (nothing dimmed): use
  `K.Dimmer(gui, 0.4, 9)` + `K.Panel{..., ZIndex = 10}`.

## Setters (runtime, no animation)
`K.SetColor(obj, spec)` (also re-tints the Outline when the object has attribute `TintedOutline`; a string spec is stored in `UIKitColor`) ·
`K.SetEnabled(btn, bool, enabledColor?)` (sets attribute `Disabled` → UIMotion shakes instead of
growing; re-enabling restores `enabledColor`, else the button's own colour saved in attribute
`EnabledColor` when it was disabled, else Primary) · `K.SetTabSelected` (attributes `TabColor`,
`Selected`) · `K.ApplyRarity(card, rarity)` (unknown: warning, Common) · `K.SetLocked` / `K.SetEquipped` (above) · `K.SetProgress`.
Motion helpers (Pop/Shake/Spin/hover) are NOT in UIKit — use UIMotion.
`UIKit.Theme` is per `require` (per script / VM): setters read the theme of the calling script
(SetLocked's default Style / Color, SetTabSelected, ApplyRarity, SetColor with role names). Every
client script that calls setters must call `K.SetTheme("<same theme>")` once after `require`,
otherwise it silently uses Studs.

## Studs finalisation (rotation-safe)
Roblox IGNORES `ClipsDescendants` on rotated UI, so the old "window-sized image inside a clipping
BG" leaked studs over the screen whenever UIMotion tilted/shook/swapped an element. Now:
- `Studs` is an element-sized ImageLabel with `ScaleType = Tile`; `TileSize` = the texture fitted to
  the WINDOW (texture aspect `K.Assets.StudsAspect` = 1.61) → same stud density everywhere, nothing
  to clip. Rounded themes put the UICorner on the image itself.
- `BG` is a plain non-clipping Frame. `K.FitClip(bg)` turns it into a CanvasGroup ONLY when it holds
  decor that sticks out (Slash, Shine sparkle, Sunray, `Spin`/`Wobble` children) — CanvasGroup is
  the one clip Roblox keeps under rotation, but it costs a render texture, so use it sparingly.
After building: `local n = K.WithVisible(window, function() return K.FinalizeStuds(window) end)` — it tiles every
Studs image AND runs FitClip on every BG; FinalizeStuds returns the number of Studs images tiled and
`K.WithVisible(window, fn)` returns whatever `fn` returns (and re-raises its error after restoring). It also upgrades legacy/template studs, so run it on old
windows too. For an invisible template, set `template.Visible = true` inside the callback.
Rule: never put oversized decor directly in a plain clipping Frame of an element that can rotate.

## 3D previews (ViewportFrame)
Don't rely on a Camera built in Studio: `CurrentCamera` references can be lost on reload. Put the
model in the viewport at build time if you like, but create/frame the camera at runtime (fit the
bounding sphere: `distance = radius / tan(fov/2) * 1.15..1.3`). Look along the model's thinnest axis
for wheels/coins. Give the viewport attribute `Turntable = 20` for a slow spin (UIMotion).

## Analysing a new template set
Dump a template compactly (dedupes repeated siblings) before designing for a new game:
```lua
local function c3(c) return string.format("#%02X%02X%02X", c.R*255+.5, c.G*255+.5, c.B*255+.5) end
local out = {}
local function walk(i, d)
  local t = {i.Name.." ["..i.ClassName.."]"}
  if i:IsA("GuiObject") then table.insert(t, "S="..tostring(i.Size).." BG="..c3(i.BackgroundColor3).."/"..i.BackgroundTransparency) end
  if i:IsA("TextLabel") or i:IsA("TextButton") then table.insert(t, ("%q %s/%s"):format(i.Text, i.FontFace.Family, i.FontFace.Weight.Name)) end
  if i:IsA("UIStroke") then table.insert(t, ("C=%s Th=%.3g %s %s Tr=%.2g"):format(c3(i.Color), i.Thickness, i.StrokeSizingMode.Name, i.BorderStrokePosition.Name, i.Transparency)) end
  if i:IsA("UIGradient") then local k = {} for _, p in i.Color.Keypoints do table.insert(k, c3(p.Value)) end table.insert(t, table.concat(k, ">")) end
  if i:IsA("ImageLabel") then table.insert(t, i.Image) end
  table.insert(out, string.rep(" ", d)..table.concat(t, " "))
  local seen = {}
  for _, c in i:GetChildren() do local k = c.Name..c.ClassName if not seen[k] then seen[k] = true walk(c, d+1) end end
end
walk(game.StarterGui.TemplateGui.Container.InventoryUI, 0)
return table.concat(out, "\n")
```
Then screenshot each template (make only it visible), aggregate fonts/gradients/images across all
descendants, and measure AbsoluteSize ratios (that's how "studs = window size" was found).
For screenshots from a user (no Studio tree), sample colours by eye: top / middle / bottom of each
gradient, outline colour (black vs tinted), corner radius, body colour + transparency — then either
register a palette (`K.RegisterColors`) or a custom theme.
