---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/reference/reference-gallery.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/reference-gallery.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Reference gallery (18 analysed screens)

> **First stop for new references: https://ui-resources.com/** (owner's mandatory UI resource site). Use this gallery when the user's pack fits.

A glossy "simulator" reference pack the user supplied. Theme = **Bright** unless noted. Common traits:
navy translucent body (#1F2B3A), cyan or gold header with a white-outlined icon on the left that
overflows the bar, square red/pink close button, rows = darker navy insets with black outer +
lighter inner edge, buttons with pastel-lit tops and an outline in a DARK SHADE of the button colour
(gold → brown, green → dark green), white Heavy text with black outline everywhere, subtle studs.
Images with a giant faded "BLOXSTOX" logo in the middle are watermarks — ignore them.

Use the recipe column with UIKit (`K.SetTheme("Bright")`) and animate with UIMotion.

| # | Screen | Layout | Recipe |
|---|---|---|---|
| 1 | **Item Shop** | Cyan header + bag icon. Vertical list of rows: square dark well with white rays + item icon, title Heavy, 3–4 line muted description, right column of 2 stacked buttons: gold "R$ 129" (Robux) above green "$ 999" (soft cash). | `Panel{Icon}` → ScrollingFrame + UIListLayout → `ListRow{Buttons={{Text="R$ 129",Color="Secondary"},{Text="$ 999",Color="Primary"}}}`. Well rays: attribute Spin 12. |
| 2 | **Gamepass Store** | Gold header + basket icon. Wide banner cards: cyan banner with 3 item slots (rays + "10,000" big counts) + headline right + gold buy button; gold VIP banner with tagline, crown art, arrow sticker "67% Off, Buy Now!"; grid of half-width coloured cards (pink "x2 Mutation Luck!", purple "Slap Hand!") with big FancyText titles. | `Surface{Color="BrightCyan"}` banners; counts = `FancyText{Gradient={Flat="#FFFFFF"}}`; `Sticker{Text="67% Off, Buy Now!"}` + arrow image; half cards = 2-column UIGridLayout of `Surface`. |
| 3 | **Gift (Lucky Block)** | Small square popup, cyan header + gift icon. Big FancyText "LUCKY BLOCK!" (white, black outline), hexagon item with radial glow and green stars, single green Claim. | Popup Aspect ~0.95; `FancyText{Gradient={Flat="#FFFFFF"}}`; `Sunray` behind icon (Spin); `Button{Color="Primary"}` centred bottom. Reveal with Effects.Pop + Confetti. |
| 4 | **Stats** | Cyan header + cubes icon. 5 rows: icon, "Label:" left, value right ("21.67B", "12:10:11"). | `StatRow` × N in UIListLayout; values via `Numbers.Count{Format="Short"/"Time"}`. |
| 5 | **Friend Rewards** | Gold banner row (icon + "Mythic Brainrot!"), white Heavy 2-line text, 3 progress bars with round avatar badges on the left ("8/10 Minutes"), green Invite button. | `Surface{Color="Secondary"}` + Text; `ProgressBar{Icon=..., Text="8/10 Minutes"}`; `Numbers.Progress` to animate. |
| 6 | **Gift Gamepass** | Cyan header + gift icon. Scrolling list of player rows: square avatar, display name Heavy, @username small, cyan Gift button right. | `AvatarRow{Button={Text="Gift",Color="Info"}}` in ScrollingFrame + UIListLayout. |
| 7 | **StarterPack** | Gold header + chest icon. 3 item slots (middle one bigger) joined by "+" signs, each with rays behind, pink tilted "OP" sticker on the top-right corner, green "+$100k" under each; wide gold R$ 999 button. | Horizontal UIListLayout of wells (`Inset` + `Sunray`), `Sticker{Text="OP"}` (Wobble), `FancyText{Gradient="TextLime"}` amounts, `Button{Color="Secondary"}`. |
| 8 | **Season pass** | Gold header + ticket icon. Column headers row (gold "Tiers" + cyan "Tier 1…N"), two lanes: big blue "Regular" tile (trophy) and big gold "Premium!" tile, cells with item name, icon, green Claim. Footer: "Level 65" + purple progress bar + green Claim All + purple Skip Tier. | Horizontal ScrollingFrame; lane tiles = `HUDTile`-like `Surface`; cells = `Inset` + Text + `Button`; footer `ProgressBar{Color="BrightPurple"}`. |
| 9 | **Free Item** (Studs-ish, purple header, no icon) | Gift with "RARE" FancyText (blue), "Item" title, "Requirements:" gold, 2 requirement bars (purple fill on brown track with text), green Claim, "or", purple "Skip ⓡ 49". | `ProgressBar{Color="BrightPurple", TrackColor=#5A3A1A}`; buttons Primary + Premium/Upgrade. |
| 10 | **New item toast** | Full-width dark strip fading at both ends, 3D model on the left (overlapping the strip), purple FancyText "NEW BRAINROT", white name, muted "(click anywhere to continue)". | `Toast{}` + model in `Toast.Viewport`; slide/pop in with UIMotion, dismiss on click. |
| 11 | **Floating notifications** | Centre-screen stacked lines, each a FancyText with its own gradient: orange "TUTORIAL:", pink "Mythic Spawned!", yellow "Picked up…", green "Collected $655k!", red "Inventory Full!". | `FancyText{Gradient="TextFire"/"TextPink"/"TextGold"/"TextLime"/{"#FF8080","#E02020"}}`; animate with `Numbers.Float` or Pop + fade. |
| 12 | **Boost icons** | Row of clover icons (green/orange/purple) with "X2/X4/X8" bottom-right, crown "50%", potion with timer "14m 59s" above. | `BoostIcon{Count="X2"}`, `BoostIcon{Timer="14m 59s"}`; Pulse attribute when < 10 s left. |
| 13 | **Forever pack** | Cyan panel, big white title left + magenta timer "00:00:00" right. Chain of reward cells (name, potion, button) separated by white arrows; first button green "Free", next grey "R$49"/"Free" (locked). Right card "Possible Reward:" with model + "$50k". | Horizontal list: `Inset` cells + arrow `Text{Text="▶"}`; `SetEnabled(false)` for future steps; timer `FancyText{Gradient="TextPink"}`. |
| 14 | **OP deal** | Floating side offer: tilted orange "OP DEAL" FancyText, item art, green "R$49". | `Sticker{Gradient="TextFire", Text="OP DEAL"}` + image + FancyText price (Wobble attribute). |
| 15 | **Spin wheel** | Circular wheel of coloured wedges (blue / white / pink alternating) with item art + name + "15%" on each, arrow pointer top, "FREE SPIN IN: 23:33" header, buttons: gold "+1 SPIN R$29", green "SPIN! [1x]", pink "+5 SPIN R$139". | Wedges = rotated ImageLabels (wedge image) in a container; spin = Tween container Rotation with Quint Out ending on the server-chosen segment; percentages from config (same rule as crates). |
| 16 | **Next update board** (SurfaceGui) | Green/white FancyText "Next Update! / Notify Here!", thumbnail image, dark timer bar "6d 23h 24m 0s". | SurfaceGui + FancyText + `Inset` timer; `Numbers.Format.Time`. |
| 17 | **Overhead tag** (BillboardGui) | Stacked: 3 icons, gold "Gold", cyan "Level 67", white name, gold "Divine", green "+25000/s", pink timer. | BillboardGui + UIListLayout of `FancyText` with different gradients. |
| 18 | **HUD tiles** | Row of rounded square tiles, each its own colour (red Store, grey Runes, blue Profile, orange Quests, teal Config), big icon, white label at the bottom. | `HUDTile{Color=...}` in UIListLayout; hover "Bounce,IconWiggle" (default). |

## Patterns worth copying
- **Two-currency buttons**: Robux price always gold/yellow, soft currency always green, stacked or side by side.
- **Icon wells with rays** make any item feel valuable; keep rays slow (10–15°/s) and low contrast.
- **Stickers** ("OP", "% Off") are tilted −8…−15°, pink/orange FancyText, slight wobble.
- **Headers carry an icon** that overflows the bar slightly — instant recognition of the window.
- **Locked future rewards** use grey buttons, not hidden cells (forever pack, season pass).
- **Notifications are coloured by meaning**: green = gain, red = problem, pink/purple = rare event, orange = guidance.

## Approved master template: Season Pass v2 (Studs theme, Nov 2026)

Approved by the user ("looks cool") after 3 rounds; Figma mock "Scene / Season Pass v2" (file key
CcfzG6M0K4cgZ06QySZLcO, which also holds "Scene / Quests"). Exact recipe and numbers →
`ux-patterns.md` → *Season / Battle pass*. When reusing it, swap any reward names for generic ones.
What made it pass, compared with the rejected tries:

| Try | Verdict | Why |
|---|---|---|
| v1: kit panel, 9 small cards, FREE/PREMIUM pills, rarity words on cards | "clunky" | tiny unreadable cards, states hard to tell apart, header only a title, premium row looked dull |
| Custom "Night Violet" theme | rejected | user wants the game's own theme every time — never invent a new theme |
| 1:1 copy of a reference (floating title, gold window line, rainbow button) | rejected | references are for LAYOUT only, not for look |
| v2: kit theme + reference layout, mocked in Figma first | **approved** | see recipe |

Reference screens it borrowed layout from: left column with two big lane cards (Free / Premium
with BUY), ~4 large tier columns, thick progress rail with numbered round nodes between the rows,
state shown by a big symbol (check), secondary money button in the header next to the close X.
