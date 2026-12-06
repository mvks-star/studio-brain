---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/reference/theme-brickpop.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/theme-brickpop.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Theme: Brickpop (measured from reference post C-15)

Source images: `refs/C-15-1.jpg` (Playtime Rewards), `C-15-2.jpg` (Limited Offer), `C-15-3.jpg`
(Are you sure?), `C-15-4.jpg` (Troll Players shop list). 1920×1080 screenshots.
Measured with `kit/measure.ps1` (`Runs` / `Col`). px are screenshot px at 1080p; % = of the window.
Status: **DRAFT, waiting for the owner's OK.**

## Look in one line
Square corners, thick black borders, vivid vertical gradients (light top → saturated bottom) with a thin
pale highlight just inside the top edge, a subtle stud texture on colored surfaces, dark see-through body,
white heavy rounded font with a dark tinted outline that is thicker at the bottom (offset shadow).

## Colors (eyedropper)
| Element | Top | Bottom | Notes |
|---|---|---|---|
| Header red (popup) | `#FFABAE` → `#ED4D4D` | `#E51C15` | 2–3px white `#FFFFFF` highlight at top, 3px light `#ED4930` line at the bottom, then 6px dark `#5D0B0D` |
| Header gold (rewards) | `#FFE552` | `#FDB82C` | same structure |
| Header blue (offer) | light cyan | `#1E9BE8`-ish | same structure (not measured in detail) |
| Header / row pink (shop) | `#D84CF3` | `#FF09FF` | |
| Button green (YES / CLAIM / buy) | `#F7F65D` (yellow) | `#22F216` | yellow → green, not light green → green |
| Button red (NO / X) | `#FF6F78`-ish | `#EE091E` | |
| Button magenta (Skip Time) | `#F239FF` | `#FD13FE` | |
| Card gold | `#FFE552` | `#FDB82C` | |
| Locked card | `#2A240C` | n/a | the card under ~85% black: reward text still faintly visible |
| Locked CLAIM bar | `#252525` | n/a | grey, text dimmed |
| Window body | black, ~25% visible (BackgroundTransparency ≈ 0.25–0.3) | n/a | the blurred world shows through |
| Inner well (offer items strip) | `#292826` + studs | n/a | lighter than body, own black border |
| Price text | `#9FFB00` | `#46F711` | green gradient text, dark green `#003000` outline |
| Crossed-out price | red text, black outline, red strike line | n/a | small, overlaps the button's top-left corner |

## Borders and highlights (no UIStroke + shadow on the same element)
| Element | Black border | Inner highlight | Bottom |
|---|---|---|---|
| Window frame | 5–6px `#050001` | n/a | n/a |
| Header | n/a (shares the window frame) | 2–3px white at top | 3px lighter line + 6px dark shade + 6px black divider to the body |
| Big buttons (YES/NO, buy) | 5px | 3–5px pale (`#FDFFD0` on green) at top | 4–5px slightly lighter strip, then the border |
| Cards / rows / small buttons | 3px | 3px pale at top and left | 3px lighter at bottom |
| X button | 3px black, then 3px dark red bevel | white X glyph with dark outline | n/a |
| Grid gaps | 4px dark between cards (cell border 3 + gap 4 + border 3) | n/a | n/a |
| Corners | **square, 0** everywhere | n/a | n/a |
| Drop shadows under panels/buttons | **none** | n/a | n/a |

Kit translation: border = outer black Frame (or UIStroke `ApplyStrokeMode.Border`) — pick ONE per element;
the pale highlight = an inner 2nd Frame/UIStroke on a child, not on the same element.

## Text
| Text | Font (closest in Roblox) | Fill | Outline | Offset down |
|---|---|---|---|---|
| Window title | Montserrat Black / Gotham Black (rounded geometric heavy) | white, slightly tinted by header | dark tinted with the header hue (`#380001` on red) ~5px | yes: outline ~5px above, ~10px below → shadow copy ~5px down |
| Body text | Montserrat ExtraBold | white | black ~5px | ~2px down |
| Button label | Montserrat Black, UPPERCASE for YES/NO/CLAIM | white | dark tinted with the button hue (`#004400` on green) | ~3px down |
| Big promo text ("Pro Pack!") | Montserrat Black | cyan gradient / orange gradient | dark navy | ~3px |
| Price | Montserrat Black | green gradient | dark green | ~2px |

Recipe (hard rule): the visible label has **no UIStroke**; under it a copy in the dark tint, same size,
`UIStroke` thickness ≈ 0.10 of text height, moved down ≈ 0.06–0.1 of text height. That gives the
"thicker at the bottom" outline.

## Proportions (1080p)
| Item | px | % |
|---|---|---|
| Confirm popup | 752 × 376 | 39% × 35% of screen, ratio 2.0 |
| Its header | 80 | 21% of popup height |
| YES / NO buttons | ~320 × 75 each, gap 15 | each 43% of popup width, 20% of height |
| Rewards window | 700 × 625 | ratio 1.12; 4×3 grid, cards 170 × 165 |
| Card CLAIM bar | ~35 tall | 21% of card |
| Shop list window | 560 × 995 (docked right, 25px from edge) | rows 530 × 145, icon tile 120 × 115 |
| Offer window | 815 × 560 | |
| Padding inside body | 8–15px | ~2% |

## Patterns worth copying
- Header: title left, secondary action (Skip Time, magenta) next to the X, X square red at the right.
- Locked card = same card, dark overlay, big white two-line timer in the middle, reward text still faintly visible.
- Price corner tag in shop rows: a diagonal green wedge in the bottom-right corner behind "Price: 99R$".
- Crossed-out "was" price sits on the buy button's top-left corner, rotated slightly.

## Not visible in the references (own decisions, owner to confirm)
- Hover / press look and window open animation: not shown (static images). Proposal: press = 0.95 scale + 2px down, hover = 1.04.
- Tabs and currency counter: not in the references. Proposal: tabs = small cards (3px border), selected = gold, others = dark grey; currency pill = dark well + green text.
- Progress bar: not in the references. Proposal: dark well + green gradient fill, 3px black border.
