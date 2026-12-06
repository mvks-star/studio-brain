---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/reference/ui-resources-tips.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/ui-resources-tips.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# ui-resources.com — Tips & Docs (owner's mandatory UI source)

Analysed from the site's Tips/Documentation tabs (screenshots in `ui-resources/`). Apply on every
screen together with the theme; when a rule here conflicts with a reference the owner gave, the
reference wins (shared rule 1). More screenshots will be added — extend this file, don't replace it.

## 1. Contrast first (`color-good-vs-bad.png`)
- Text must be easy to read on its background. Bad: saturated red panel + bright green title + light-grey
  placeholder on white input + yellow button. Good: calm light panel, dark title, dark-grey input with light
  placeholder, ONE accent colour (blue) for the main button.
- Few colours per screen: background family + text colour + one accent for the primary action. Too many
  colours confuse; important elements must be the ones that stand out.

## 2. Colour theory → how we pick a palette (`colour-theory.png`)
| Concept | Use in Roblox UI |
|---|---|
| Complementary (opposite on the wheel) | Primary/CTA button vs panel colour, promo badges — maximum contrast |
| Analogous (neighbours) | Panel, header, tabs of one window — harmony |
| Triadic (3 evenly spaced) | Rarity / category colours that must stay distinct |
| Monochromatic (one hue, different value/saturation) | Layers of one window: body → inset rows → borders → hover |
| Warm vs cool | Warm (gold, orange, red) = energy: rewards, buy, alerts. Cool (blue, navy, teal) = calm: menus, backgrounds |
| Hue / Saturation / Value | Change **value** for layers and states, change **hue** only for meaning (accent, rarity, danger) |
Rule: pick a base hue, build the window monochromatically, add one complementary accent for the CTA.

## 3. Dark themes: near-black, not #000 (`dark-palette.png`)
Never use pure `#000000` for big surfaces; use near-blacks and step the **value** up for each layer
(background → panel → inset/row → hover/selected), ~6–12 RGB points per step.
| Neutral | Cool/blue-ish | Warm |
|---|---|---|
| `#0A0A0A` Rich Black, `#0C0C0C` Oil Black, `#121212` Charcoal Gray, `#161618` Jet Black, `#181818` Iridium, `#191919` Dark Slate Gray, `#1B1B1B` Coffee Bean, `#212121` Midnight Blue, `#252525` Outer Space, `#2A2A2A` Jet | `#0B1215` Obsidian, `#11181C` Arsenic, `#101720` Smoky Black, `#1D1F21` Gunmetal, `#212427` Dark Gray, `#212124` Charleston Green, `#222428` Ebony, `#242526` Black Olive, `#212A37` Oxford Blue | `#100D08` Black Chocolate, `#232023` Eerie Black |
Example ladder (cool): `#101720` bg → `#1D1F21` panel → `#212A37` row → `#2A2A2A`/lighter hover.

## 4. Text-on-background grid (`text-on-bg-contrast-grid.png`)
Readable text colours per background (plain text, no stroke). Anything not listed = poor.
| Background | Good text colours |
|---|---|
| Red | yellow, green, blue, cyan, white, dark grey, black |
| Orange | blue, black |
| Yellow | red, blue, purple, pink, brown, black |
| Green | red, blue, pink, brown, black |
| Blue | red, yellow, green, cyan, white |
| Cyan | red, orange, yellow, purple, pink, brown, black |
| Purple | red, blue, green, white, brown, black |
| Pink | red, blue, white, brown, black |
| White | red, yellow*, blue, purple, brown, dark grey, black (*only bold/stroked) |
| Brown | yellow, green, cyan, purple, pink, white, black |
| Dark grey | red, orange, yellow, green, cyan, purple, pink, white, brown |
| Black | red, orange, yellow, green, cyan, purple, pink, white, brown |
Notes: white and black are the safest text colours; orange/pink/green text is the riskiest on colour.
Our default **UIStroke on text** raises legibility, but don't rely on it to rescue a POOR pair — change the colour.
(Grid read from the image by Claude; if a cell looks wrong, re-check `text-on-bg-contrast-grid.png`.)

## 5. UIAspectRatioConstraint — don't spam it (`aspect-ratio-constraints.png`)
- Good: one constraint per **window/region** so sizes stay right on every device; on a TextLabel when the
  text must scale.
- Bad: on a child whose parent already has one for no layout reason; on every frame in the tree. It is
  visually messy and can degrade performance.
- Good tree: `Window(ARC) > Center(ARC) > Frame + UICorner > Close, Header > TextLabel(ARC + UIPadding),
  ScrollingFrame > UIGridLayout > cells (no ARC each)`, `Left(ARC) + UIListLayout`, `Right(ARC) + UIListLayout`.
- Kit note: UIKit adds ARC to windows and to **rows sized by width inside a UIListLayout** — that's a valid
  layout reason, keep it. Don't add extra ARCs to cells of a UIGridLayout or to nested plain frames.

## 6. AnchorPoint (`anchor-point.png`)
AnchorPoint is the point of the object that `Position` refers to: `(0,0)` top-left, `(1,0)` top-right,
`(0.5,0.5)` centre, `(0,1)` bottom-left, `(1,1)` bottom-right (X grows right, Y grows down).
- Centred window: `AnchorPoint (0.5,0.5)` + `Position (0.5,0,0.5,0)`.
- Corner HUD: anchor to the same corner you place it in (bottom-right button → `AnchorPoint (1,1)`,
  `Position (1,-pad,1,-pad)` or the scale equivalent) so it never leaves the screen on any resolution.

## 7. UI vs UX (`ui-vs-ux.png`)
- **UI** = how it looks: layouts, colours, buttons, icons; everything visible, readable, accessible.
- **UX** = how it works: research, usability testing, prototyping; efficient and meets the player's need.
Check both: a beautiful window that takes 4 taps to buy fails UX (see `ux-patterns.md`).

## 8. Nested corners and even padding (`corner-radius-and-padding.webp`)
- Two strokes / a frame inside a frame: **inner CornerRadius = outer CornerRadius − gap between them**
  (outer 15 px, gap 5 px → inner 10). Same radius on both leaves an ugly empty wedge in the corner.
  In Scale: compute both in px on the target viewport, then convert (§10 CornerRadius formula).
- Padding must be **equal on all four sides** (e.g. 17 px each). Check by placing equal squares on every
  side; with Scale padding remember X uses width and Y uses height, so equal px ≠ equal scale numbers.

## 9. UI objects (Docs)
- Holders: **ScreenGui** (screen), **BillboardGui** (faces the camera, above heads/items),
  **SurfaceGui** (on a part's face).
- Layout/constraints: UIAspectRatioConstraint (keep W÷H), UISizeConstraint (min/max size),
  UITextSizeConstraint (min/max text size — use with TextScaled), UIListLayout, UIGridLayout,
  UIPageLayout (swipe pages/tabs), UITableLayout, UIPadding, UICorner, UIStroke, UIGradient,
  UIFlexItem + flex on UIListLayout (flexible rows).
- Elements: Frame, **CanvasGroup** (fade/transparency of a whole group at once — use for window
  open/close fades), TextLabel, ImageLabel, ViewportFrame (3D preview), VideoFrame, TextButton,
  ImageButton, TextBox, ScrollingFrame.

## 10. Scale vs Offset (Docs)
- `Size/Position = {ScaleX, OffsetX}, {ScaleY, OffsetY}`; Scale = fraction of the **parent**, Offset = px.
- Use **Scale** for layout and sizing (responsive), **Offset** only for tiny precise tweaks. Final px =
  `Scale × ParentSize + Offset`.
- Px → Scale: `scale = px ÷ parentPx` (480 of 1920 → 0.25). Design reference viewport: 1920×1080.

**Px → Scale formulas (then set Offset to 0):**
| Property | Formula |
|---|---|
| Position X / Y | `px ÷ viewportWidth` / `px ÷ viewportHeight` |
| UIPadding Left/Right · Top/Bottom | `px ÷ viewportWidth` · `px ÷ viewportHeight` |
| UIListLayout / UIPageLayout Padding | vertical list `px ÷ viewportHeight`, horizontal `px ÷ viewportWidth` |
| UIGridLayout CellPadding | `UDim2.fromScale(pxX ÷ vpW, pxY ÷ vpH)` |
| UIGridLayout CellSize | `UDim2.fromScale(cellW ÷ vpW, cellH ÷ vpH)` + **UIAspectRatioConstraint in the grid** with `AspectRatio = cellW ÷ cellH` |
| ScrollingFrame CanvasSize | `pxX ÷ vpW`, `pxY ÷ vpH` (but prefer AutomaticCanvasSize, §13) |
| UICorner CornerRadius | `px ÷ min(vpW, vpH)` |
Reverse (bake to Offset for a fixed screenshot/export only): `px = scale × viewportAxis + offset`, set Scale 0.
Never ship baked Offset UI as the responsive layout.

## 11. UIAspectRatioConstraint maths (Docs)
- `AspectRatio = width ÷ height` in px (200×100 → 2; square → 1). From Scale: px = `Scale × ParentPx + Offset` first.
- `DominantAxis = Width` → width stays, height follows; `Height` → the opposite.
- Children sized in Scale follow their constrained parent's box, so they usually need no ARC of their own (§5).

## 12. AutomaticSize (Docs)
- Children of an AutomaticSize container must use the matching **SizeConstraint**:
  AutomaticSize **Y** → children `SizeConstraint = RelativeXX`; **X** → `RelativeYY`; **XY** → `RelativeXY`.
- UIListLayout Padding inside AutomaticSize can break → use thin invisible spacer frames (or add dividers from code).
- With AutomaticSize Y, UIPadding Top/Bottom may not apply → invisible spacer frames at top/bottom
  (AutomaticSize X → spacers left/right).

## 13. ScrollingFrame (Docs)
- Empty space / cut-off items come from a fixed CanvasSize like `{0,0},{2,0}`.
- Fix: `CanvasSize = {0,0},{0,0}` + `AutomaticCanvasSize = Y` (X for horizontal lists), items laid out by a
  UIListLayout/UIGridLayout with Scale sizes + ARC per the grid rule (§10).
