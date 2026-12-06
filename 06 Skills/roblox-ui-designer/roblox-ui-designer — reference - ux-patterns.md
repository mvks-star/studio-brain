---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/reference/ux-patterns.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/ux-patterns.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# UX patterns & screen recipes

## Universal rules
1. **Hierarchy**: header (what is this) → toolbar/tabs (where am I) → content → primary action
   bottom/right. One green primary action per view.
2. **Feedback**: hover/press/click on every button (UIMotion.Buttons, automatic), busy state while waiting on the server
   ("Opening...", "Buying..."), failure = shake + keep state, success = pop/sunray.
3. **Honesty**: price on the button, disabled-but-visible when unaffordable, duplicates and
   conversions spelled out ("DUPLICATE +$600"), gacha odds identical to server config.
4. **State, not mode**: show current state on the item (EQUIPPED pill, level pill, lock veil)
   instead of hidden toggles.
5. **Recoverability**: every modal has Continue/Close; destructive or expensive (> ~10× base
   price) actions get a confirm popup (Notifications V2 style: header, question, Decline red /
   Accept green).
6. **Consistency**: same component for the same job everywhere; same colour = same meaning.
7. **Data in configs**: never hard-code prices/odds/names in UI. Controllers overwrite Studio
   placeholder text from configs on Init.
8. **Lifecycle**: windows close when a round/match starts; open/close through the game's window
   manager so only one main window is open at a time. Overlays (reveal, results) sit above with
   high ZIndex and are not managed as main windows.

## Recipes

### Shop / Store (wide or standard panel, Pink header for Robux, Yellow/Amber for soft currency)
Sections in a vertical ScrollingFrame: banner offers (gradient inset, title in caps, price buttons
row), then grids of products. Each product: card + price button. Limited offers: timer text in
gradient + "LIMITED TIME ONLY" multi-colour word art.

**Robux shop layout (owner reference, 2026-11-24 — studio-brain `03 References/Shop UI Reference (2026-11-24).md`):**
- **One ScrollingFrame with every section**, each section has a star + title header and padding between
  cards; **navigation tabs on top** (Featured · Items · Passes · Cash · Limiteds) jump to the section
  instead of scrolling. Variant: the same tabs as a vertical column on the left.
- **Order:** Featured (juiciest bundles/packs, crossed price) → Items → Passes → Cash → Limiteds → **Codes last**.
- **Gift button** (small gold square with a gift icon) next to the price on every product.
- **Active tab is highlighted and follows the scroll** (owner rule, TDS reference 2026-11-24): the tab
  of the section currently on screen gets the accent background/gradient, the rest are grey; while
  the player scrolls, the highlight moves to the next section's tab by itself.
- **Owned** passes/items: the price button turns into a grey "OWNED" button (gift stays, so friends
  can still be gifted). Minimal card: dark plate, art, name + type line (Bundle / Gamepass / Tower).
- **Bundles**: header ribbon with the name, items joined with "+", "+ MORE", value line
  ("1,300+ OF LOOT"), crossed price → real price on a green button.
- **Cash ladder**: small packs in a row of three, the two biggest as wide cards below with a chest
  art — bigger packs must be the better deal (Robux per cash).
- **Limiteds**: card per item + Robux price + gift + countdown timer under each (`3d 0h 38m`).
- **Codes section at the very bottom of the shop**, never inside Settings (few players open Settings).
  Players scroll past every offer to reach it = free ad. One short line where to get codes
  ("JOIN GROUP + LIKE THE GAME TO USE CODES · USE CODE 350KLIKES"), input box + green Redeem button.
- Crossed price: the fake "was" price below, **or for Roblox Plus subscribers the real base price**
  from `GetProductInfoAsync` (`UserBasePriceInRobux` crossed, `PriceInRobux` shown) — studio-brain
  `04 Workflow/Monetization Tricks.md`. Untested idea.

### Inventory — loadout variant (one item per slot, non-simulator)
For games where the player equips ONE item per category (one vehicle, one trail, one skin): category tabs, card grid,
details with preview, stat bars and ONE action (EQUIP → EQUIPPED, disabled). No Equip Best, Unequip All, Delete or slot
counters. Optional loadout strip showing what is equipped per category. Built as static frames in StarterGui.

### Inventory (standard 1.61 panel, Rust header)
TabBar (one tab per category, each its own colour) → left: "Collected X / Y" + 4–5 column
ScrollGrid; right: Details inset (rarity word, name, big preview card, level pips, description,
primary button). Owned first, then by rarity. Locked: veil + "?" + hint + button that leads to
the source ("Open Crates"). Primary button states: Equip (Green) / Equipped (Grey) / Open Crates
(Yellow) / Locked (Grey + shake).

### Crate / Gacha / Egg (wide 1.75 panel, Amber header)
Info bar (cash + "Live server odds • every pull is independent"). One column per crate tier:
title bar in tier colour + price pill, preview well (3D viewport of the crate + tinted sunray +
"BETTER ODDS!" tag on the premium tier), DROP CHANCES list (one light row per rarity: swatch,
rarity word in rarity gradient, exact % right-aligned, Common→Mythic), category split note,
x1/x3/x5 buttons with total cost subtext, grey when unaffordable.
- Single open → full-screen reveal (choreography in the roblox-ui-motion skill): dim fades in,
  crate drops in, charges ~1.3 s (growing shake + swell + pulse rings; click/Space/A skips), burst
  = rarity-tinted flash + shockwave ring + confetti scaled by rarity (Legendary+: screen shake +
  second confetti wave from the top), then twin counter-rotating rays, card lands with an elastic
  swing, labels/pill/buttons pop in sequence, card breathes. Outcome pill: NEW! / ↑ UPGRADE I /
  DUPLICATE +$X (no "!" after roman numerals — "I!" reads as "II"). Open Again (with cost) + Continue.
- Multi open → results panel (Violet header): summary line ("Premium Crate x5 • 2 New •
  1 Upgrade • +$600"), all cards in one row, revealed one by one (0.18 s apart) with alternating
  elastic swing, ring per card, confetti + rays only behind Epic+, refund floats up as "+$600";
  Open Again xN + Continue. Never replay the single animation N times.

### Rewards / Daily / Playtime (standard panel)
Grid of day cards; claimed = Grey + check, today = highlighted outline + pulse, future = dim.
Big Claim button (Green) bottom; countdown text when nothing to claim.
- **Claimed state (owner rule 2026-11-25, X-15)**: the card is darkened (dark overlay over the gift)
  + a big green checkmark on top + "Claimed" instead of the timer. The owner will supply the check icon.
- Playtime grid example: 4×2 gift tiles on a blue sunray, amount "+5" bottom-right, timer "7m 25s" under it.

### Season / Battle pass (APPROVED master template — 1.667 panel, Violet header)
Built with the game's own theme (`K.Panel{Color="Violet", Aspect=1.667, HeaderHeight=0.139}`,
window 0.62 × 0.66 of screen). All numbers are scale; Body = the panel's padded Body.
- **Header**: kit title (narrow its box to 0.55 width so it can't overlap), then a secondary money
  button **Skip Tiers** (Robux price as Subtext, colour themed to the window — the approved build
  used Pink on a Violet header; "»" glyph sticker on its left edge) at
  pos (0.7925, 0.5) size (0.208, 0.64) of the header, then the kit CloseBtn. Use the header for
  one monetisation/utility button, never leave it title-only.
- **XP strip** (Body y 0, h 0.112): Dark inset; round Violet level badge (RelativeYY 0.81), season
  timer ExtraBold muted-lilac (0.066, 0.094, size 0.365×0.375), XP bar = Dark inset + Violet fill
  (0.066, 0.531, size 0.712×0.3125), "340 / 500 XP" right-aligned.
- **Lane column** (x 0, w 0.2): two coloured tiles, y 0.14 and 0.5175, h 0.343 each (12 px gap at
  722 px window): **FREE** = `Cyan`, ticket icon 0.61 high; **PREMIUM** = `Yellow`, icon 0.49 high +
  Green **BUY** button with Robux price (centre y 0.801, size 0.826×0.276). The premium lane is the
  pass's sales spot — not a tiny pill.
- **Track** (Dark inset, x 0.217, y 0.14, w 0.783, h 0.72, ClipsDescendants): horizontal
  ScrollingFrame, scrollbar hidden; one Frame per tier, `Size (0.515, 1)` with
  `SizeConstraint = RelativeYY` → ~4.3 columns visible, the cut-off last one signals scrolling.
  Per column: rail segment (h 0.044, dark #1A1030, Violet fill for reached tiers, half fill on the
  current tier — segments per column always line up), round node 0.1165 (Violet reached / Dark),
  free card centre y 0.223, premium card centre y 0.777, card size (0.83, 0.379).
- **Card** = coloured surface (gradient + `Bevel 0.025` + studs): name on top (Heavy, Max 18),
  icon centre 0.488 size 0.5 (RelativeYY), bottom area by state:
  - Claimable → rarity gradient + Green **CLAIM** button (centre 0.833, size 0.795×0.214);
  - Claimed → `Dark` + reward faded 0.65 + big checkmark (0.548) + grey "CLAIMED";
  - Locked free → `Dark` + reward still visible (0.45) + SMALL lock badge top-right (0.274 at
    0.835, 0.315) + "LOCKED";
  - Locked premium → dark gold `{"#7A5A12","#4A360A","#2A1E05"}` + same lock badge + gold "PREMIUM".
  Never cover the reward with a big lock — players must see what premium gives.
- **Footer** (y 0.888, h 0.112): XP hint ExtraBold left (w 0.6, Max 15 so it stays one line),
  **CLAIM ALL (n)** Green primary bottom-right (w 0.226).
- Spacing at a 722 px wide test window: 10–12 px between every block, 7 px card↔node (≈17 px at
  1080p). Icons: lock rbxassetid://127840518509577, check rbxassetid://113622468789402.
- **Owner reference 2026-11-25 (X-03 Throw For Style)** — must-haves in any pass layout:
  - top row = always **FREE**, bottom row = always **PREMIUM** (paid);
  - the FREE / PREMIUM lane tiles stay fixed on screen; only the reward track scrolls left↔right;
  - a header plate above each column with the tier number ("Lvl." label at the left), scrolling with the track;
  - claimed = reward semi-transparent + green checkmark;
  - footer: "Lvl 100" + XP bar with "130548 / 1252785 XP" (shows how the tier fills), **SKIP** (buy the
    next tier) and **CLAIM** (take everything available) side by side; "Premium Pass" buy button in the header.

### Custom ProximityPrompt (owner reference 2026-11-25, X-03)
For a themed prompt (game style or a special function), `Style = Custom` + own BillboardGui:
- Green square key button with the keybind letter in the middle (E / gamepad / tap icon per input).
- If the prompt has `ObjectText` / `ActionText`, a dark plate slides out of the button to the right:
  ObjectText small in **yellow** (extra info) above, ActionText in **white** (main action).
- No texts → only the green key button, no plate.
- Hold prompts: fill the button/plate with progress during `HoldDuration`.

### Quests (SUPERSEDED 29.11 by the Catch the Artist frame — see SKILL.md; kept for history)
Approved Nov 2026 ("everything else is perfect"; Figma mock "Scene / Quests"). Example theme: header `Ocean`, accent
`Cyan` (selected tab + GO), Robux button `Yellow`. Panel 0.5375 × 0.593, `HeaderHeight 0.139`.
Content box = padded Body; all numbers are fractions of it.
- **Header**: title (box narrowed to 0.45 width), **REROLL** (swap one quest, Robux price as
  Subtext, dice icon sticker at its top-left, tilted −12°) at pos (0.792, 0.5) size (0.2, 0.642)
  of the header, then the kit CloseBtn.
- **Toolbar** (y 0, h 0.1): tabs DAILY (accent colour = selected) at x 0 and WEEKLY (Grey =
  unselected) at x 0.192, each w 0.1806; reset timer right-aligned, w 0.361, light tint of the
  header hue.
- **List** (container FULLY transparent — no background, no stroke; the rows themselves are the
  surfaces. y 0.1296, h 0.7222): vertical ScrollingFrame, `AutomaticCanvasSize Y`,
  UIPadding top 0.03 / sides 0.0114, UIListLayout. Spacing without offsets: each quest is a
  transparent **slot** `Size (1, 0.0837)` with `SizeConstraint RelativeXX`; the visible **Row**
  (Light inset) fills 0.886 of the slot height → the rest is the gap. ~4.5 rows visible.
- **Row** (fractions of the row): icon well (Dark inset, RelativeYY 0.769 at x 0.0097) · title
  Heavy left (0.0837, 0.103, size 0.545 × 0.41) · progress bar (Dark inset + Green fill, "6 / 20"
  centred inside; 0.0837, 0.564, size 0.545 × 0.308) · reward pill (Dark inset, icon + gold amount;
  0.652, 0.218, size 0.146 × 0.564) · action button right (anchor 1, 0.5 at 0.988, size 0.165 × 0.667).
  States: **CLAIM** Green · **GO** accent (takes the player to the activity) · **CLAIMED** Grey with
  a check icon, row text/icons greyed. Sort: CLAIM → GO → CLAIMED.
- **Footer** (h 0.1185 at the bottom): daily bonus (Dark inset, w 0.7376: Yellow icon tile, title,
  Yellow progress bar w 0.67, gold reward text right) + **CLAIM ALL (n)** Green primary (w 0.2471).
- Review fixes that made it work: balanced row (no empty gap between reward and button), footer on
  the same margin as the rest, finished quests at the bottom.

### Offer popup / Revive (APPROVED templates, Nov 2026 — Figma "Scene / Offer Popups")
Three sizes for three moments. Generic content; theme each by context.

**A. Offer modal** ("Wait! Free spin", limited deal, leave-intent gift) — approved "perfectly made".
`K.Panel{Aspect=1.495, HeaderHeight=0.1495, Margin=0.03125}`, size 0.4 × 0.42, header themed
(gold `Yellow` for a free gift; pick another hue for paid deals). Content-box fractions:
- Icon well (Dark inset, ClipsDescendants) x 0, y 0.0432, size 0.3667 × 0.679, tinted kit Sunray
  (Transparency 0.55, size 1.3) behind the icon (0.73).
- Right column x 0.4, w 0.6: headline Heavy (y 0, h 0.1358) · description Bold, AlignY Top,
  2 lines (y 0.1543, h 0.1914) · two perk pills side by side (y 0.3827, h 0.1111, w 0.2867, second at
  x 0.7133; NO studs; promo colour that contrasts the header, e.g. Pink on gold; give both the same
  MaxTextSize) · timer bar Dark inset + fill (y 0.574, w 0.4833, h 0.074) with "17s" right (w 0.1).
- Bottom: NO THANKS Grey, no studs (x 0, y 0.8025, size 0.3667 × 0.1728) · primary Green
  (x 0.4, y 0.7778, size 0.6 × 0.2222; price as Subtext only when it costs Robux).
- Don't make the header and the primary the same colour — the CTA must pop.

**B. Revive card** (compact, auto-dismiss — no header, no close, no "no thanks").
Frame black @0.4 + outer black stroke 0.012 + inner white 0.01 @0.75, aspect 3.733, size 0.3,
bottom-centre (0.5, 0.8). Icon well RelativeYY 0.787 at x 0.0286 (rays + potion-style icon) ·
"REVIVE?" Heavy (0.268, 0.12, 0.389 × 0.267) · one info line ExtraBold warm tint ("Keep progress
• 6s shield"; 0.268, 0.4, 0.389 × 0.173) · timer bar (0.268, 0.667, 0.3036 × 0.12) + "8s" (0.582,
0.627, 0.075 × 0.2) · Green REVIVE button with price Subtext, anchor (1, 0.5) at 0.9714, size
0.2857 × 0.64.

**C. Revive button** (one tap, optional). Transparent holder aspect 2.286 (size 0.2): Green kit
button (0.03125, 0.157, size 0.9375 × 0.786) with Title moved right (0.3067, 0.109, 0.5467 ×
0.4545, MaxTextSize 30) and a dark rounded price pill (black @0.55, UICorner 0.5; 0.37, 0.6, 0.42 ×
0.309) · icon breaking out of the top-left corner (centre 0.1375, 0.314, RelativeYY 0.8) over a
red/orange tinted Sunray (centre 0.1406, 0.321, RelativeYY 1.07) · round countdown badge on the
top-right corner (Sunset gradient, UICorner 0.5, centre 0.95, 0.2, RelativeYY 0.4).
Verified clearances: title ↔ icon 11 px, ↔ badge 16 px, ↔ pill 6 px at a 235 px wide button.

### Ad rewards ("Watch for rewards", Nov 2026 — Figma "Scene / Ad Rewards")
`K.Panel{Aspect=1.894, HeaderHeight=0.1818, Margin=0.024}`, size 0.55 × 0.5, header `Amber`
(warm reward hue; never the same colour as the green CTA). Content-box fractions:
- Subtitle centred (0.5, 0) anchor (0.5, 0), size 0.6 × 0.1146 (narrow box so stickers above the
  strip never overlap it).
- Reward strip (Dark inset, y 0.15625, h 0.5729): 6 cards, card i at x (28 + i·152)/952, y 0.0727,
  size 0.1429 × 0.6818, exact rarity-ladder gradients (Common → Mythic), Bevel 0.025, NO studs,
  icon centred (0.5, 0.5, RelativeYY 0.667). Odds under each card ((x−6)/952, 0.7818, 0.1555 ×
  0.1545), all the same size; odds must match the server config.
- Card badges ("OP!", "BEST VALUE"): NOT settled yet. Flat pink boxes looked cheap, and the shaped
  badge kit (starburst / ribbon / sash / tab) was rejected too ("looks bad"). Redesign pending —
  until then leave cards without badges.
- **FREE** button Green centred at the bottom (anchor 0.5, 1; size 0.3151 × 0.2083), title
  centred — no extra icon tile inside (looked cluttered).

### Robux price = crossed-out "was" price + real price (ALWAYS, Nov 2026 rule)
Every button or label that costs Robux (gamepass, dev product, starter pack, skip timer, revive)
shows a crossed-out higher price before the real one, so the deal reads as more valuable:
- Fake price = real × 1.05–1.15, rounded to a "store" number ending in 9 (499 → 549, 99 → 109,
  20 → 22). Never more than ~15%, keep it believable.
- One RichText line on the button title (or Subtext when the button has a word title):
  `<font color="#B9B9B9" transparency="0.15"><s>\u{E002}549</s></font>  \u{E002}499` — old price
  grey and dimmed, strikethrough, two spaces, then the real price in normal white. Set
  `RichText = true` on that label (UIKit.Text has `RichText = true`, but Button labels must be
  switched on after building: `button.Title.RichText = true` / `button.Subtext.RichText = true`).
- Helper:
  ```lua
  local function PriceText(actual)
  	local fake = math.floor(actual * 1.1 / 10 + 0.5) * 10 - 1
  	if fake <= actual then fake = actual + math.max(1, math.floor(actual * 0.1 + 0.5)) end
  	return ('<font color="#B9B9B9" transparency="0.15"><s>\u{E002}%d</s></font>  \u{E002}%d'):format(fake, actual)
  end
  ```
- The real price comes from the product config / `MarketplaceService:GetProductInfo` at runtime;
  the fake price is computed from it, never stored separately.

### Starter pack (Nov 2026 — built in UIBootcamp, waiting for review)
`K.Panel{Aspect=1.6, HeaderHeight=0.14, Margin=0.025}`, size 0.5 × 0.6, header `Yellow` (gold =
"pack"); content box aspect ≈ 1.95. Fractions of the content box:
- Header: title box narrowed to 0.5; offer timer = Dark inset pill (anchor 1, 0.5 at 0.895, size
  0.21 × 0.62 of the header) with a clock icon breaking out of its left edge, "23:59:12" right-aligned.
- Subtitle ExtraBold light-gold, centred, y 0, size 0.8 × 0.09 ("Only once — …").
- 3 item wells (Dark inset + tinted Sunray + icon 0.72) centred on y 0.40: middle well h 0.54
  (the hero item), sides h 0.44, centres x 0.1685 / 0.5 / 0.8315; gold "+" between them (x 0.3215,
  0.6785). Names under every well at y 0.705, h 0.085 (cash amount in `TextMoney`, others white).
- One Green BUY button centred at the bottom (anchor 0.5, 1; size 0.42 × 0.17) whose title is the
  crossed price line — no word needed, the price IS the label.

### Free gift (timed gift every N minutes, Nov 2026 — built in UIBootcamp, waiting for review)
Two pieces: a HUD button that counts down, and a popup that offers the random reward.
- **HUD button**: transparent TextButton, aspect 0.8, `RelativeYY` size 0.15. Round `Yellow` studded
  circle (size 0.92 × 0.736, centre y 0.62) with the reward icon (0.62), timer "2:04" Heavy at the
  circle's bottom (y 0.88), rainbow title "FREE GIFT!" above (y 0.11, h 0.2, `TextRainbow` Rotation 0,
  outline `#2A0A3A`, `GradientScroll = "Right"`), red "!" badge hidden until the gift is ready.
  Keep a visible gap between the title and the circle (no overlap).
- **Popup**: `K.Panel{Aspect=1.8, HeaderHeight=0.165, Margin=0.025}`, size 0.5 × 0.55, header themed
  (`Ocean` in the build); content box aspect ≈ 2.3. Round reward circle left (size 0.74 of the height,
  y 0.04) · right column from x 0.36: reward name Heavy (y 0.02, h 0.19) · value box Dark inset with
  `TextMoney` text ("+20% for 60s"; y 0.25, h 0.25) · buttons row y 0.56, h 0.26: wait button
  (Grey with the countdown "0:16" → turns Green "CLAIM" at 0) w 0.29, and the skip button (Robux
  colour themed, `Yellow` here) w 0.33 right-aligned: "CLAIM NOW" + crossed price Subtext + red "!"
  badge on its corner · footer line ExtraBold "You get a FREE gift every 3 minutes!" (h 0.12).
- Reward is rolled on the server from a weighted config (cash, boost, potion…); the popup only shows it.

### Money text (Robux / cash amounts) — APPROVED Nov 2026, optional style
Default choice for a price or cash amount ("\u{E002} 99", "R$ 99", "$1,500", "+250 coins" in money
context) — use it when the amount sits on its own (under an item, on a card, in the HUD); keep plain
white text when the amount is inside a coloured button where green would clash:
`K.Text{Text = "\u{E002} 99", Weight = "ExtraBold", Gradient = "TextMoney"}` → vertical gradient
`#6FFF00 → #3CFF00 → #0FB500` (Rotation 90), white fill, BLACK outline 0.10 ScaledSize, Miter
joins, MaxTextSize capped. Sits under / on the item it prices, no box behind it. `\u{E002}` is the
Robux glyph inside Gotham.

### Rainbow — APPROVED Nov 2026, optional style
Use when something should be marked as rainbow: the one special / limited / OP / exclusive thing on
a screen, never more (a screen full of rainbow means nothing is special). Palettes `Rainbow` (backgrounds) and
`TextRainbow` (lighter, for text), both 7 hues with the first repeated last.
- Rainbow button: `K.Button{Color = "Rainbow"}`, then set its `UIGradient.Rotation = 0` (horizontal
  spectrum), remove studs, add a `Shade` child (black, transparency 1 → 1 at 0.5 → 0.6 at the
  bottom) for the depth that the vertical ramp normally gives. Title: `TextRainbow` gradient
  Rotation 0 with a dark outline `#1A0626` 0.14 so it reads on the rainbow background.
- Rainbow text: `TextRainbow` Rotation 0, outline `#2A0A3A` 0.14.
- Animate: attributes on the UIGradient `GradientScroll = "Right"` / `"Left"`, `GradientSpeed = 0.2`
  (button) / `0.35` (text) — run text and background in opposite directions so the text never
  matches the colour behind it. Needs `UIMotion.Gradient` (roblox-ui-motion skill).

### Confirm / Notification
Confirm (V2): small panel, header colour of the action, one-line question, Decline (Red) /
Accept (Green) side by side. Toast (Popup): bottom-right dark box, Heavy title + ExtraBold line,
auto-dismiss 3–4 s.

### HUD
Left/right column of square icon buttons (dark tile, coloured outline, icon, caps label below,
red "!" badge for attention). Currency box bottom-left: dark inset, green gradient number,
green "+" button. Never cover the centre during gameplay; hide menus during rounds.
- **Secondary windows in the topbar (TopbarPlus)**: dark pill buttons with an icon + short word
  (Emotes, Settings, Daily Rewards) next to Roblox's own buttons, so the left/right HUD columns stay
  for the main actions (owner reference 2026-11-24).
- **Friend bonus next to Invite**: above the "Invite Friends" button a two-line label — title in caps
  ("FRIEND BOOST") and the exact gain in gold ("+5% CASH PER FRIEND"), so the reason to invite is visible.
- **Spin button with a counter**: one round icon (the wheel itself), caption under it "Spin" + the
  number of spins left in gold ("Spin 0x"). No frame, no tile — minimal (owner reference 2026-11-25, X-01).
- **Gamepass side icons**: a column of single icons at the screen edge, each = one gamepass icon on a
  soft spinning sunray glow (glow colour per pass). Tap → that pass's purchase prompt (owner reference
  2026-11-25, X-01).

- **Friend Boost, minimal (X-15)**: one dark pill — friend icon (**required**) + "Friend Boost: +15%".
- **Starter pack on the HUD (X-15)**: small tile "Starter Pack" + pile of reward icons + "Only ⬡29".
  Shown only for the player's first ~30 min / 1 h / 24 h of playtime (pick per game), then removed from
  the HUD — stays buyable in the shop.
- **Simulator only (X-15)**: power/level bar with "195/734", a paid "OP Auto Clicker" (green ON) and a
  "FREE Auto Clicker" (red OFF) next to it; under the bar 3 Robux packs "+10K / +250K / +10M Power" with the
  price in a green Robux badge on the corner; very cheap boost passes "Only ⬡2 — 2x Power", "Only ⬡3 —
  x1.5 Money" (rainbow optional).
- **Floating "+N" (juice, X-15)**: every gain spawns its own "icon +250K" line; lines stack/overlap and
  float up, so frequent rewards read as a stream. Uses roblox-ui-motion.

### Rebirth (owner reference 2026-11-25, X-15)
- Two columns **Before → After** with arrows, one row per multiplier ("x4K Power → x8K Power",
  "x16 Money → x16 Money"), each row coloured like its currency.
- A short red warning line saying exactly what resets and what stays
  ("Rebirthing only resets your Level & Power!") — the player must not be scared or surprised.
- Progress bar to the next rebirth ("Level 1/20").
- Buttons: green **Rebirth** + purple **Skip** (Robux price badge) to skip the requirement.

### Button style catalogue (X-13 @sameerpuri, owner 2026-11-25)
20 button designs, each made in green, blue and orange — so **the design is independent of the colour**;
pick a design, then recolour. Image: `studio-brain/00 Inbox/files/x-2026-11-23/x13_sameerpuri_buttons.jpg`
(the .psd is not downloaded — remember the designs only). Text = white caps with black outline unless noted.
Green set, left column (L) / right column (R), top to bottom:
1. L — square corners, thick black outline, faint stud/tile pattern inside. R — rounded, vertical gradient (light top), dark outline.
2. L — glossy: curved white highlight streaks at both ends. R — horizontal gradient cyan → lime, small sparkle star on the top-right corner.
3. L — soft pill, no outline, pastel, mixed-case "Button", soft glow shadow. R — 3D bevel: white top rim + dark bottom band, sparkle.
4. L — rounded, black outline, faint stud pattern, mixed-case. R — yellow→green with a light diagonal slash at the top-right.
5. L — flat dark green, thin lighter border, plain white text (minimal). R — yellow top → green bottom gradient.
6. L — double outline (black outer + white inner rim), raised glossy. R — flat dark green, green text, no text outline (ghost/inverted).
7. L — frosted white→green texture, black serif text, no outline. R — italic text, small diamond pattern on the left, glossy diagonal stripe on the right.
8. L — flat translucent grey-green glass, thin border, light text (disabled look). R — cylinder: glossy light top band + dark bottom band, embossed text.
9. L — full pill, cyan-green, white "bubble" highlight dots top-right (candy). R — lime gradient, lighter thin-outline text.
10. L — mint pill with a light centre (radial), black bold text. R — mint-green solid gradient, thick outline.
Use as a menu of variants when a game needs its own button look; the default theme stays as in X-24.

### Default theme frames (X-24 CfxZidan Stud UI Pack, owner 2026-11-25)
Owner: "almost ideal" reference for the **default** look of frames this skill builds. Look: dark
translucent panel, gradient header in the window's own colour, red square X, bold white text with a
dark outline (shadow offset down), bright rarity-coloured tiles (gold / purple / blue / white-grey),
green = action, pink/purple = Robux. Screens: `studio-brain/03 References/files/ui/x24-cfxzidan-2026-11-25/`.
- **HUD**: 3 centre-top tabs (SHOP green / HOME blue / SELL orange); left 2×2 coloured square buttons
  with "!" badge; top-right starter pack tile on sunrays with red "-50%".
- **Notifications**: bottom-centre bar, gradient dark in the middle → fully transparent at both ends;
  error text red ("Not enough Coins!"), success green ("+100 Coins"); stack.
- **Gamepass cards**: 2×2, each its own colour; name, perk line, picture right, green "99 R$" + gift button.
- **Daily shop**: bar "New items in 12:00:00" + purple "Refresh 49 R$"; 4×2 item tiles with stock
  ("2 left", low stock red "1 left"); sold out = grey tile, dark picture, "0 left", red "SOLD OUT".
- **Playtime rewards**: rainbow "Skip Time" (Robux) in the header; locked tile = "Unlock In" smaller and
  greyer, timer bigger and whiter; claimed = grey + big green check.
- **Spin wheel**: sectors are cards (name, picture, amount, chance %); the won sector turns gold;
  "Free Spin in: 11:59:50"; big "SPIN (5)" shows spins left; side box "Buy Spins" +1/+5/+10 with prices.
- **Battle pass**: level track (numbered green squares) runs **between** the FREE and PREMIUM rows;
  "Season 1" + "Ends in 12d 4h" bar + gold "GET PREMIUM".
- **Quests**: scrolling list, Daily / Weekly tabs with red count badge (completed), "Resets in",
  card = reward icon "+500", title, description, progress "3/5", Claim right; big "Claim All (n)" at the
  bottom when 2+ are ready.
- **Achievements** (new frame): "12/40 Completed" bar; cards with stage icons, task, reward; special/rare
  ones gold, normal dark grey; states Claim / "Completed!" / progress "70/100".
- **Inventory** (call it inventory, not pets): header counters "3/5" equipped, "12/100" slots; rarity tiles
  ("Equipped" / "x1.5"); right detail panel (rarity, picture, name, stats, Equip green, Delete red);
  bottom "Equip Best" / "Unequip All".
- **Sell**: left "Sort By" (Stat / Value) + "Select All" (quick sell); selected tiles get a white border;
  footer "Total Value" of the selection + "SELL (n)".
- **Upgrades** (simulators): scrolling rows — icon, name, "x1 → x2" (new value green), two prices
  stacked: game currency (green) and Robux (pink); maxed = grey "MAX".
- **Worlds**: banner cards with the world picture, "x2 Coins in this world"; states "You are here!" (grey
  Teleport), open (green Teleport), "Locked!" + price or "Needs Rebirth 5".
- **Trade**: the local player is **always on the left** ("You"), the other on the right — on both clients;
  limited slot grid each, value, "Not ready" / green "READY!"; below a searchable scroll of your items
  ("Added" marks); big READY! (green) / CANCEL (red).
- **Trade request toast**: small side plate — icon, "Player Name wants to trade!", Accept / Decline, and a
  shrinking bar **without numbers**; when empty the request auto-declines.
- **Profile**: left card (avatar, name, @username, gold title); right public stats + "Best" items;
  bottom buttons only for features the game has (Trade / Gift / Add Friend or none).
- **Gift players**: search bar + rows (icon, name, @username, green GIFT).
- **Invite friends**: gold plate "+10% Cash for every friend playing with you!"; reward tiers 1/3/5/10
  friends (claimed check / Claim / "Invite 2 More"); bar "3 / 10 Friends"; big "INVITE FRIENDS!".
- **Free reward**: reward card left, two checkbox rows "Like the Game" / "Join the Group", "CLAIM!".
- **Custom hotbar** (only when a themed one is needed; base on Satchel): row of dark square slots with
  the slot number top-left and the item icon; the selected/hovered slot sits slightly higher with a light
  yellowish outline and the tool name above it; a separate red button at the right end opens the full
  inventory.
- **Confirm popup — one modular frame**: colour, title, text and buttons adapt to the action — buy
  (green header "Purchase", "Buy X? It costs 500 Coins.", Cancel / Buy), delete (red "Are you sure?",
  "This can't be undone." with "can't" red, No / Yes), sell, etc.

### Group rewards — steps variant (X-15, optional)
Left: gift card "Group Gift" + "Limited!"; right: "FREE REWARD!", one line of what to do, then numbered
step plates "1. Join the Group!" / "2. Like the Game!" and the claim button ("CLAIMED" when done).

### Group rewards (owner reference 2026-11-25, X-01)
Minimal two-column window: left — reward picture on sunrays in a dark inset with the amount ("+50")
under it; right — one short line "Join our **ROBLOX** group to claim this reward!" (keyword in gold)
and one big green "Claim!" button at the bottom. Nothing else.

### Update log (owner references: TDS 2026-11-24, X-01 2026-11-25)
Left column = list of update cards (icon, name, "2 days ago" / version), newest on top; right = banner
with the title + date, "~ What's New? ~", bullet text, all scrolls. Only for released games with
frequent updates. Optional admin "Edit" / "+ New update" buttons visible to admins only (by UserId).

## Accessibility & platforms
- Text never below ~14 px at 1366×768; use `UITextSizeConstraint` max to stop giant text on 4K.
- Colour is never the only signal: rarity word + colour, lock icon + veil, pill text + colour.
- Gamepad: keep buttons `Selectable`, give windows a sensible first selection, Space/A skips
  animations. Touch: whole card is the hit area (`Hit` button), not just a small label.

## Icon packs available locally (owner, 2026-11-26)
Before drawing or generating an icon, check the owner's packs in `D:\Studio\AssetsZIP\Assets\UI\`
(details and licenses: vault `03 References/UI Icon & Kit Packs.md`):
- **Keybind hints** (`vector-keyboard-controls`, RhosGFX): keyboard keys + mouse buttons, Black / White /
  Outline / No Outline — use them to show what to press in complex mechanics, tutorials, prompts.
- **Emojis** (`vector-emojis`) instead of default emoji; **ranks** (`vector-ranks`: Bronze → Onyx, diamond /
  hexagon / shield) for levels and leagues; **hats** (`vector-hats`) just in case.
- **Season events** (`Events Icon Pack v3`, Gvesster): Christmas, Halloween, Valentine's Day.
- **Stud UI Kit V2 [Bespoke]**: ready stud-style frames for the owner's own games and Catch the Artist (agreed with Bespoke) — never for other
  commissions / client games (license).
Uploading: vector icons only, and only to group 924166676 — see `claude-setup/NO-UPLOADS.md`.

### Robux Shop showcase (Studs, 2026-12-03 — built in Ragdoll Sledding `StarterGui.ShopShowcase`, waiting for review)
Layout from the Bespoke shop in Catch the Artist (sheet `studio-brain/03 References/files/ui/theme-sheets/bespoke-*`),
look = Studs. `K.Panel{Aspect=1.45, HeaderHeight=0.12, Margin=0.02, Color="Secondary"}`, size 0.6 × 0.82,
header button "Gift Shop" (Premium, no studs). Body = transparent ScrollingFrame + UIListLayout (scale padding),
rows sized by width with `UIAspectRatioConstraint` (DominantAxis Width):
- Section titles: plain `K.Text` Heavy rows (aspect 14).
- **Starter pack banner** (aspect 3.1): `K.Surface` Info; `FancyText` "STARTER PACK" TextGold top-left; dark
  Inset tag "EPIC BUNDLE" (TextPurple) top-right; 3 `K.Card` Epic in a horizontal list; right column: clock icon +
  "Ends in hh:mm:ss", Primary buy button with crossed-out price (`PriceText`), FancyText "ONE TIME ONLY!";
  footer line "Owned items give Coins instead!".
- **Gamepass cards** 2 × 2 (row aspect 4.2, cards 0.49 wide, each its own role colour): icon 0.56 RelativeYY at
  x 0.16 with a Sunray 0.95 behind it, title + perk left-aligned at x 0.34, Primary buy bottom-right (no studs).
- **Coin tiers** 3 in a row (aspect 3.3): Surface Primary, amount TextGold with brown stroke (green money text
  on a green card is unreadable), coin icon + Sunray, dark Inset tag "% EXTRA" (best tier = TextRainbow,
  scrolled by UIMotion), Secondary buy with crossed-out price.
- Motion (`ShopShowcaseController`): Windows.Open + cards Pop staggered 0.04 s, sunrays `Spin`, rainbow
  `Gradient.Scroll`, `Pulse` 0.04 + `Effects.Shine` every 2.5 s on the pack's buy button, live countdown.
  Verified in Play: sunray rotation changes, rainbow keypoints change, window scale 1.0, no errors, all text fits,
  nothing leaves its card.
