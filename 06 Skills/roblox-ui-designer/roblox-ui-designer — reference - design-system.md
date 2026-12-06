---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/reference/design-system.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/design-system.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Design system

Two built-in themes. "Studs" was measured from the TemplateGui set (Inventory, Shop, Index,
Settings, Rebirth, Upgrade, DailyRewards, Teleport, Fuse, Quests, Voting, FreeReward,
Notifications, Codes, PlaytimeRewards, AdminPanel, RNGSpin, Trading, HUD). "Bright" was sampled
from the reference pack (see reference-gallery.md). All values are what `UIKit` implements.

## Themes (`K.SetTheme(name)` before building)
| | Studs (default) | Bright |
|---|---|---|
| Window body | #000000 @ 0.5 | #1F2B3A @ 0.12 (navy) |
| Outline | pure black | Tinted: dark shade of the surface colour (gold button → brown edge) |
| Corners | square | Panel 0.025, Box 0.06, Button 0.1, Pill 0.3, Tile 0.12 (scale of smaller side) |
| Dark inset | #000 @ 0.55 | #111923 @ 0.2 |
| Light inset | #FFF @ 0.95 | #2C3B4D @ 0.35 |
| Solid inset | #0E0E10 @ 0.1 | #172230 @ 0 |
| Header role | Rust | BrightCyan |
| Roles | Primary Green, Danger Red, Secondary Yellow, Tertiary Orange, Info Cyan, Premium Pink, Upgrade Violet, Disabled Grey, Empty Dark | same roles mapped to Bright* palettes |

Custom theme = copy a theme table, change Roles/Body/Insets/Corners/Outline, `K.SetTheme(myTable)`.
Rounded themes automatically switch the stud overlay to a CanvasGroup so studs clip to the corners.

## Colour specs (accepted by every Color / Gradient field)
| Spec | Result |
|---|---|
| `"Primary"` | theme role → palette |
| `"Green"`, `"BrightGold"`, `"Epic"` | palette or rarity gradient |
| `"#3BA7FF"` or `Color3` | ONE base colour → `K.Ramp` 3-stop gradient (lighter top, base, deeper bottom) |
| `{Base="#3BA7FF", Light=0.5, Dark=0.2}` | ramp with custom strength (0..1) |
| `{"#a","#b","#c"}` | explicit stops, evenly spaced |
| `{{0,"#a"},{0.3,"#b"},{1,"#c"}}` | positioned stops |
| `{Flat="#hex"}` | solid colour |
| `ColorSequence` | used as is |
`K.RegisterColors{ Mint = {...} }` adds names; `K.Gradient(obj, spec, rotation, transparencySeq)`
also takes a transparency NumberSequence (fading edges).

## Typography
| Use | Font | Weight | Outline (UIStroke, ScaledSize) | Max text size |
|---|---|---|---|---|
| Window title | GothamSSm | Heavy | 0.08 | 48 |
| Button label | GothamSSm | Heavy | 0.11 | 32 (14 for tiny) |
| Item name on card | GothamSSm | Heavy | 0.12 | 26–28 |
| Rarity word / secondary | GothamSSm | ExtraBold | 0.11–0.12 | 22–24 |
| Paragraph / description | GothamSSm | Bold | 0.10 | 16–18 |
| Input text (TextBox) | GothamSSm | ExtraBold, colour #E0E0E0 | 0.09 | 32 |

Family string: `rbxasset://fonts/families/GothamSSm.json`. Text is white (#FFFFFF), always
`TextScaled = true` + `UITextSizeConstraint`. Coloured text = white text + `UIGradient`
(rarity words, "LIMITED TIME" labels). Muted text = #C8–#E0 grey.

## Gradients (Rotation 90, top → bottom)
| Name | Stops | Typical use |
|---|---|---|
| Green | #FFF600 → #3CFF00 → #0FB500 | Buy, Equip, Accept, Claim, Open |
| Red | #FF7700 → #FF3C00 → #D50000 | Close X, Decline, Delete |
| Yellow | #FFF600 → #FFC300 → #D57200 | Secondary action, gold |
| Orange | #FFE100 → #FFBB00 → #D54000 | Tertiary ("Unequip All") |
| Grey | #D3D3D3 → #BABABA → #707070 | Disabled, Equipped, unselected tab |
| Blue | #00FFF2 → #00D0FF → #008ED5 | Info, Rare |
| Cyan | #00FFE1 → #00D0FF → #0064D5 | Continue / neutral primary, Settings header |
| Purple | #FF00E5 → #BF00FF → #8700D5 | Epic |
| Violet | #AB3DFF → #932DFF → #6A00FF | Upgrades/levels, Quests header |
| Pink | #FF00DD → #FF00A1 → #DD0004 | Robux shop, promo tags |
| Magenta | #FB00FF → #CC00FF → #8000D5 | Rebirth header |
| Lime | #95FF00 → #33FF00 → #1FBD00 | Teleport header |
| Amber | #FFCC00 → #FF8000 → #D55900 | Upgrade / crates header |
| Rust | #FF8800 → #D76400 → #AD4200 | Inventory header |
| Sunset | #FFEA00 → #FFA600 → #FF1E00 | Playtime rewards header |
| Ocean | #00D9FF → #0091EB → #0456D0 | Codes header |
| Dark | #3A3A3A → #262626 → #141414 | Empty pips / slots |
| BevelHighlight | #FFF4B3 → #FFFFFF | Inner highlight stroke gradient |

Bright palette (pastel-lit tops, used by the Bright theme roles):
| Name | Stops |
|---|---|
| BrightGreen | #E2FF6E → #A8F02A → #62BE12 |
| BrightRed | #FF7A95 → #F23D5F → #C9183F |
| BrightGold | #FFE680 → #FFC93A → #F29C12 |
| BrightOrange | #FFC07A → #FF9433 → #E0650F |
| BrightCyan | #7DF3FF → #33D6F7 → #12A9E0 |
| BrightBlue | #7CE2FF → #2EC0F5 → #0E8CD8 |
| BrightPink | #FF8AD0 → #FF4DAE → #E0258A |
| BrightPurple | #D98BFF → #AE4BFF → #7E22E6 |
| BrightGrey | #E6E6E6 → #C4C4C4 → #8F8F8F |

Fancy text gradients (for `FancyText` / `Sticker`; outline auto = 30% value of the last stop):
TextGold #FFF7A8→#FFD23A→#FF9F1A · TextFire #FFE27A→#FF8A2B→#FF3B2B · TextPink #FFB3E6→#FF4DC4→#D61F9A ·
TextPurple #E6B3FF→#B25CFF→#7A22E6 · TextLime #F2FF9E→#8CFF3A→#2FD12F · TextCyan #C2FBFF→#4FE3FF→#159FE0 ·
**TextMoney #6FFF00→#3CFF00→#0FB500** (every Robux / cash amount; ExtraBold, BLACK outline 0.10 — not the auto tint)

Rainbow (horizontal, Rotation 0; first hue repeated last so a scrolling gradient loops):
Rainbow #FF3B3B→#FF9A2B→#FFE22B→#4CFF3A→#2BD9FF→#4D6BFF→#C04DFF→#FF3B3B ·
TextRainbow #FF6B6B→#FFB04D→#FFF04D→#7CFF5A→#5AE6FF→#7A8CFF→#D57AFF→#FF6B6B (approved, optional — see ux-patterns → Rainbow)

## Rarity ladder
| Rarity | Tile gradient | Word gradient | Solid |
|---|---|---|---|
| Common | #F4F4F4 → #C9C9C9 → #8E8E8E | #FFFFFF → #DADADA → #A8A8A8 | #C9C9C9 |
| Uncommon | #B6FF4A → #3CFF00 → #0FB500 | #6FFF00 → #3CFF00 → #0FB500 | #3CFF00 |
| Rare | #00FFF2 → #00D0FF → #008ED5 | same | #00D0FF |
| Epic | #FF00E5 → #BF00FF → #8700D5 | #FF66F0 → #D04DFF → #9B2BE0 | #BF00FF |
| Legendary | #FFF600 → #FFC300 → #D57200 | #FFF600 → #FFC300 → #FF9500 | #FFC300 |
| Mythic | #FF6200 → #FF1E00 → #D40000 | #FF8A3D → #FF2E2E → #E00000 | #FF1E00 |
| Exclusive | #FF00DD → #FF00A1 → #DD0004 | #FF66EB → #FF2EB5 → #E0004B | #FF00A1 |

Display order is always Common → Mythic (ascending).

## Edges (UIStroke, all ScaledSize, Contextual)
| Element | Outer black | Inner white highlight |
|---|---|---|
| Window body | 0.008 | 0.007, transparency 0.75 |
| Header bar | 0.06 | 0.05, transparency 0.65 + BevelHighlight gradient |
| Button (on child `Container` frame) | 0.08 (0.05 for close X) | same thickness, 0.65 + gradient |
| Item tile | 0.025, Miter | 0.025, transparency 0.5, Miter |
| Pill / tag | 0.07 | 0.07, 0.65 |
| Dark inset (search bar, lists) | 0.03–0.08, Miter | 0.03, 0.9 |
Use `BorderStrokePosition.Outer` for black and `.Inner` for white. Square corners.

## Surfaces
- Window body: `#000000` @ 0.5 transparency.
- Light inset (toolbars, list rows): `#FFFFFF` @ 0.95 + inner white stroke @ 0.9.
- Dark inset (search, wells, previews): `#000000` @ 0.55–0.65 + strokes.
- Solid inset (cards inside a window): `#0E0E10` @ 0.1.
- Full-screen modal dim: `#000000` @ 0.25–0.35, `Active = true`.

## Assets
| Key | Asset | Notes |
|---|---|---|
| Studs | rbxassetid://82443028083298 (the owner's texture — reuse it anywhere studs are needed: UIKit, Brickpop, other kits) | On every coloured surface. Sized to the WINDOW (FinalizeStuds) so density is uniform. |
| Slash | rbxassetid://112589768271794 | Gloss slash in header top-left. |
| Shine | rbxassetid://118158003530604 | Sparkle burst behind item icons, transparency 0.1. |
| Sunray | rbxassetid://116499879226954 | Rays behind rewards; tint with rarity colour, spin slowly. |
| SunraySoft | rbxassetid://138697200333310 | Softer rays. |
| Trash | rbxassetid://72452476105638 | Delete button icon. |
| Search | rbxassetid://78436755454675 | Search field icon. |
| Chevron | rbxassetid://95495811511188 | Pagers / dropdowns. |
| Placeholder item | rbxassetid://95347905813717 | Template icon only. |
If these assets are not available in another game (private), keep the structure and swap the IDs.

## Sizes (fraction of screen, window keeps aspect)
| Window type | Size | Aspect |
|---|---|---|
| Standard (inventory/shop/quests) | 0.5375 × 0.593 | 1.61 |
| Narrow (settings) | 0.29 × 0.59 | ~0.79 |
| Tall (upgrade/rebirth/teleport) | 0.37 × 0.72 | ~0.83 |
| Wide (trading, crates) | 0.62 × 0.63–0.66 | 1.75 |
| Popup (codes/free reward) | 0.37–0.46 × 0.39–0.44 | ~1.4 |
Header height: 0.13–0.14 of window height. Body margin: 2.2% of width.
Grid gaps: ~1.5–2.5% of width. Toolbar height ~11–13% of window height.
