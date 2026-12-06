---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/reference/components.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/components.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Components (UIKit API + anatomy)

All builders take a `spec` table; common keys: `Name, Size, Position, AnchorPoint (default 0.5,0.5),
LayoutOrder, ZIndex, Parent`. Every `Color`/`Gradient` key takes a colour spec (design-system.md).
Load in edit mode with:

```lua
local K = require(game.ReplicatedStorage.Modules.UIKit:Clone())
K.SetTheme("Studs") -- or "Bright" / custom table, BEFORE building
```

## Panel (window shell)
`K.Panel{Name, Title, Color="Header", Icon? | IconGlyph?, Size, Aspect=1.61, HeaderHeight=0.138, Closable=true, Margin=0.022, Slash=true}`
→ `{Frame, Header, Title, Icon, Close, Body}`. Sets attribute `UIWindow = Name` (UIMotion.Windows finds it).
```
Frame  theme body colour, strokes (inner white .007 @.75, outer .008), UIAspectRatioConstraint, UICorner (Bright)
├ Header  full width, top, gradient, bevel, BG(studs) + Slash
│ ├ Icon    optional, 1.15× header height, left
│ ├ Title   left aligned after the icon, 55% header height, Heavy, outline .08, max 48
│ └ CloseBtn  square, right edge, Danger colour, glyph "X", HoverStyle "Bounce,Tilt"
└ Body   area under header with UIPadding = Margin → put content here
```

## Button
`K.Button{Name, Text, Subtext?, Color="Primary", Glyph? | Icon?, Bevel=0.08, Max=32, TextScale=0.6, Studs=true, HoverStyle?}`
```
TextButton  white bg + gradient, Text="" (label is a child), attributes UIKitButton, UIKitColor
├ Container  strokes: Highlight (inner) + Outline (outer)   (+ UICorner copy in Bright)
├ BG         clipped studs (CanvasGroup when rounded)
├ Title      Heavy, outline .11 (Subtext variant: Title y .36 h .46, Subtext y .75 h .32)
├ Icon       Glyph variant: single symbol; Icon variant: image left + left-aligned Title
```
HoverStyle (UIMotion.Buttons) defaults to "Default,Shine,Punch" for UIKit buttons.

## Text / FancyText / Sticker
`K.Text{Text, Weight="Heavy"|"ExtraBold"|"Bold", Max, Stroke=0.1|false, StrokeColor, Color, Gradient, AlignX, AlignY, RichText, Rotation}`
`K.FancyText{... Gradient="TextGold", Stroke=0.14}` — gradient fill + dark tinted outline (headlines, prices, timers).
`K.Sticker{Text, Gradient="TextPink", Rotation=-12}` — tilted promo text ("OP", "OP DEAL", "67% Off!"); give it attribute `Wobble = 4` for life.
RichText works with outlines: `'Cash: <font color="#7CFF4F">$1,000</font>'`.

## Inset / Surface
`K.Inset{Style="Dark"|"Light"|"Solid", Stroke=0.03}` — wells, toolbars, list rows, side panels (theme colours).
`K.Surface{Color="Secondary", Bevel=0.03, Studs=true, Rotation=90}` — coloured box: promo banner, gamepass card, coloured strip.

## Pill (tag)
`K.Pill{Text, Color, Size, Rotation, Max}` — "NEW!", "EQUIPPED", "↑ UPGRADE I", "+$600". Recolour with `K.SetColor(pill, "Upgrade")`, text at `pill.Title.Text`.

## Card (item tile)
`K.Card{Name="Template", Rarity, Title, Image}`
```
Card (transparent)          attribute Rarity
├ Tile  rarity gradient, strokes Highlight/Outline, BG(studs + Shine)
│ ├ Icon (ImageLabel)  ├ Glyph (TextLabel, emoji)  ├ Viewport (ViewportFrame)
│ ├ RarityLabel (y .775, rarity text gradient)  ├ NameLabel (y .90)
│ └ Lock (black@.35 veil + "?") — hidden
├ EquippedPill (top, Primary) — hidden
├ LevelPill (top-left, Upgrade) — hidden
└ Select (white outer outline) — hidden
```
For clicks add a transparent TextButton `Hit` on top with attribute `Scale = false` and animate the card itself (Hover layer + Shine) in the controller.

## Rows (reference pack)
- `K.ListRow{Title, Description, Icon|Glyph, RayColor, Buttons={{Text,Subtext,Color,Icon},...}, Aspect=4.4, ButtonsWidth=0.26, Style="Solid"}` — shop / offer row: icon well with slow rays, title + muted description, stacked buttons right.
- `K.StatRow{Icon|Glyph, Label, Value, Aspect=6}` — stats / leaderboard line.
- `K.AvatarRow{DisplayName, Username, Image, Button={Text="Gift", Color="Info"} | false, Aspect=5.2}` — player lists (gift, invite, trade).
Rows carry their own UIAspectRatioConstraint — put them in a UIListLayout and size them by width.

## ProgressBar
`K.ProgressBar{Fill=0..1, Color="Primary", Text, Icon (round badge on the left), TrackColor, Bevel=0.08}`
Children `Fill`, `Label`, `Badge`. Instant: `K.SetProgress(bar, alpha, text)`; animated: `UIMotion.Numbers.Progress`.

## HUD pieces
- `K.HUDTile{Text, Icon|Glyph, Color="Info", HoverStyle="Bounce,IconWiggle"}` — square menu tile (Store / Quests / Config).
- `K.BoostIcon{Icon|Glyph, Count="X2", Timer="14m 59s"}` — active boost with multiplier / timer.
- `K.Toast{Title="NEW BRAINROT", Subtitle, Hint, Gradient="TextPurple"}` — full-width announcement strip with faded edges and a `Viewport` slot.

## ScrollGrid / TabBar / Sunray / Dimmer
- `K.ScrollGrid{Columns=5, CellAspect=1, Gap=0.02}` — AutomaticCanvasSize Y, aspect-locked cells, side padding so outer strokes aren't clipped.
- `K.TabBar{Tabs={{Name, Text, Color}, ...}}` — runtime `K.SetTabSelected(btn, selected)` (selected = its colour, others Disabled).
- `K.Sunray{Color (Color3), Transparency, Size, Spin=20}` — attribute `Spin` makes UIMotion rotate it while visible; add an aspect constraint 1.
- `K.Dimmer(parent, 0.3)` — full-screen modal dim.

## Setters (runtime, no animation)
`K.SetColor(obj, spec)` (also re-tints the Outline in Tinted themes) · `K.SetEnabled(btn, bool, enabledColor="Primary")`
(sets attribute `Disabled` → UIMotion shakes instead of growing) · `K.SetTabSelected` · `K.ApplyRarity(card, rarity)` · `K.SetProgress`.
Motion helpers (Pop/Shake/Spin/hover) are NOT in UIKit — use UIMotion.

## Studs finalisation (rotation-safe)
Roblox IGNORES `ClipsDescendants` on rotated UI, so the old "window-sized image inside a clipping
BG" leaked studs over the screen whenever UIMotion tilted/shook/swapped an element. Now:
- `Studs` is an element-sized ImageLabel with `ScaleType = Tile`; `TileSize` = the texture fitted to
  the WINDOW (texture aspect `K.Assets.StudsAspect` = 1.61) → same stud density everywhere, nothing
  to clip. Rounded themes put the UICorner on the image itself.
- `BG` is a plain non-clipping Frame. `K.FitClip(bg)` turns it into a CanvasGroup ONLY when it holds
  decor that sticks out (Slash, Shine sparkle, Sunray, `Spin`/`Wobble` children) — CanvasGroup is
  the one clip Roblox keeps under rotation, but it costs a render texture, so use it sparingly.
After building: `K.WithVisible(window, function() K.FinalizeStuds(window) end)` — it tiles every
Studs image AND runs FitClip on every BG. It also upgrades legacy/template studs, so run it on old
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
