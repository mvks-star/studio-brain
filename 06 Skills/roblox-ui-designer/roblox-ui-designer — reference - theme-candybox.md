---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/reference/theme-candybox.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/theme-candybox.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Theme: Candybox (measured from reference post C-28)

Source: `refs/C-28-1.jpg` (Store window + tabs + HUD + hotbar + XP bar), 3840×2160. Measured with
`kit/measure.ps1`; px below are converted to **1080p** (4K ÷ 2). Status: **first build 17.11** (Figma mock "Scene / Candybox Store" + Studio Store and HUD frames). No checker texture yet.

## Look in one line
Bright cartoony surfaces with a **checkerboard texture**, **rounded corners**, a **double edge** on everything
(thin white outer rim + thick dark border tinted to the surface colour), a light inner rim at the top, a
**light (not dark) window body**, white/very light text with a dark tinted outline, rounded heavy font.

## Edges (the signature)
| Element | White outer rim | Dark border | Inner light rim (top) | Bottom inner strip |
|---|---|---|---|---|
| Window | 4px `#F7FFFF` | 9px navy `#00213D` | 5px `#9CFEFF` on the header | — |
| Header → body divider | — | 7px navy `#05193A` | 5px light `#87C6FC` above it | — |
| Cards | — | 5px (top) / 9px (bottom) dark tint of the card (`#380009` red, `#301600` orange) | 5px lighter tint (`#FF73D5` on pink) | 5px light (`#F8ACB0` on red) |
| Buttons (Buy) | 2px `#FFFFF8` | 4px dark green `#0B2800` | 4px `#ECFF81` | 4px `#B5FAC1` |
| Tabs | 2px `#F8FFF8` | 4px `#0E2600` | 4px `#EFFFAB` | 4px `#BFFBC5` |
| X button | — | 3px `#300005` | 3px pink `#FF8699` | — |

Kit translation (owner's v4 recipe): black/dark border = UIStroke **Outer** tinted; white rim = a 2nd Outer
stroke with BorderOffset (or the parent's padding); inner light rim = UIStroke **Inner**, gradient light → tint.

## Colours (top → bottom)
| Surface | Gradient | Notes |
|---|---|---|
| Header (cyan) | `#27EAFC` → `#00CCFF` → `#00A4FF` | checker squares ~+8% lighter |
| Window body | `#D8EFF7` (light blue-white), opaque | between cards: 8px gaps of this colour |
| Card pink→red (Apple) | `#FF95D7` → `#F70E84` → `#FB3455` → `#FA2D34` | diagonal: pink top-left, red bottom-right |
| Card orange (Bananas, Cookie) | `#FFD590` → `#F8AE57` → `#DF8D5D` | |
| Card purple (Blueberries) | light violet → `#8A2BE2`-ish | not measured in detail |
| Buy / Food tab (green) | `#ECFF81` → `#ACFE3A` → `#68F978` | yellow-green top, mint bottom |
| Inactive tab | light grey checker `#D9D9D9` → `#B8B8B8` | grey text outline |
| X button | `#FF3052` → `#EA0931` | white X with dark red outline |
| Big HUD buttons (Sell/Base/Buy) | green / blue / orange, same edges | |

## Texture
Checkerboard on every coloured surface: squares ≈ 32px at 1080p (≈ 3% of screen height), lighter squares
~+8–10% brightness, very subtle. Same kind of overlay as studs (tile image, high transparency).
v2 (17.11): halftone pattern #1 from `halftones.md` (`rbxassetid://139216152517035`, Tile 60px, ImageTransparency 0.82) on the header, the 4 cards and the Sell/Base/Buy buttons. A true checker texture still needs an upload.

## Corners
Rounded everywhere: window radius ≈ 20px at 1080p (≈ 0.03 of the window height); cards, buttons, tabs ≈ 0.08–0.12 of their height.

## Text
| Text | Font (closest in Roblox) | Fill | Outline |
|---|---|---|---|
| Window title "Store" | **Fredoka One** (rounded heavy) | very light cyan `#C1EFFF`, not pure white | navy `#001940`, 4px top / 6px bottom (small drop) |
| Card titles | Fredoka One | white with a light tint of the card | dark tint of the card (`#3D0707` on red) |
| Prices / "+500 HP" | Fredoka One | white | dark tint, coin icon left |
| Button labels | Fredoka One | white | dark green |

## Proportions (1080p, screen 1920×1080)
| Item | Size | % of screen |
|---|---|---|
| Store window | ~964 × 640 (corrected 17.11, was misread as 520) | 50% × 59%, centred, top at y 100 |
| Header | ~100 | 16% of window height |
| Cards (2×2) | ~460 × 236 | gap 8–10px, fill the whole body |
| Buy button | ~200 × 58 | bottom-right of the card |
| Tabs under the window | 3 × ~310 × 58 | outside the window, 16px under it |
| X | ~58 × 58 square, rounded | right of the coin counter |
| HUD | top buttons 286–332 × 84; side tiles 110 × 111; hotbar slots 106 × 108 (step 123); XP bar 966 × 28 at y 1040 | positions in `kit/examples` build notes |

## Patterns in the reference
- Coin counter + green "+" button in the header, left of the X.
- Item art overflows the card's right side (big icon), price row with coin icon, stat line "+500 HP" at the bottom-left, Buy bottom-right.
- Tabs sit OUTSIDE the window, below it (Food selected = green, others grey).
- HUD: square tiles with icon + label (left), wide top buttons (Sell / Base / Buy), hotbar with numbered slots, XP bar with % and "lv. 25".

## Open questions for the owner
1. Checker texture: prepare a PNG for you to upload, or try a public one from the Creator Store?
2. Font: Fredoka One (Roblox has it) — OK?
3. Which frames to build in this theme: the Store window only, or Store + tabs + HUD pieces?

## v2 changes (owner + Gemini review, 17.11)
- Every icon = placeholder `rbxassetid://121789793513013` (global rule, `claude-setup/ASSETS.md`).
- Text: plain UIStroke (ScaledSize 0.13 of font size), no offset copy.
- Depth: `UIShadow` on every bordered surface (colour = border colour 35% darker, BlurRadius 0, offset down 9% of height; window 1.8%).
- HUD: two round "2x" boosts bottom-right; Settings no longer shows a lock (placeholder icon).
- Hierarchy in Studio: `StarterGui.CandyboxTest.Stage` (16:9) → `StoreFrame` (Store window + tabs) and `HUD`.

## v3 (17.11): built with `kit/Candybox.luau`
- `C.Surface`: gradient + UICorner + 3 UIStrokes (Border Outer dark, Rim Outer white offset by the border, Inner white 0.5 no gradient) + UIShadow (cards: Offset {0,0},{0.06,0}, Spread {0.03,0},{0,0}) + static gloss (`112589768271794`, clipped) + optional white checker (`4503678079`, gradient transparency top 1 → bottom 0).
- `C.Text`: TextLabel straight into the parent, UIStroke LineJoinMode Bevel. `C.Icon`: placeholder + Sunray child, ZIndex 1 below (ScreenGui ZIndexBehavior = Global).
- `C.Group`: container + UIListLayout/UIGridLayout, scale padding only. `C.Tile`: square button, label {1,0},{0.25,0} at {0,0},{0.825,0}.
- Verified numerically: 45/45 text strokes Bevel, 0 text holder frames, 34/34 surfaces with 3 strokes, 26/26 icons placeholder + sunray below, 17 layouts, 0 offset paddings.
- Hierarchy: `CandyboxTest.Stage` → `StoreFrame` (list: `Window` [Header (Left/Right groups), Cards grid], `Tabs`) and `HUD` (TopBar, LeftMenu [Tiles grid, Store], RightMenu, Hotbar, XPRow, Coins, Boosts).
