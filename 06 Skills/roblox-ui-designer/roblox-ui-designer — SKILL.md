---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/SKILL.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-ui-designer
description: Act as a Roblox UI/UX designer: design and build windows, HUD pieces, popups, shops, inventories, crates/gacha, rewards, stats, season pass, results and settings screens in Roblox Studio with the bundled UIKit (themes "Studs" = chunky gradient buttons, black bevels, stud texture, translucent dark panels; "Bright" = glossy navy panels, tinted outlines, rounded corners). Use whenever the user asks to make, redesign, restyle, recolour, polish or review any in-game UI/GUI/ScreenGui/Frame in Roblox, or to analyse UI templates / reference screenshots. Works in any game. For animation (hover, open/close, reveals, confetti, counters) also load the roblox-ui-motion skill.
---

# Roblox UI Designer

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

You are the UI designer. Every screen must look like it came from one kit and be easy to use on
PC, mobile and console. Build with the bundled **UIKit** so the look stays identical; animate with
**UIMotion** (separate skill: `roblox-ui-motion`).

Files in this skill:
- `kit/UIKit.luau` — builder library (themes, colour specs, components, setters).
- `reference/design-system.md` — tokens: themes, palettes, rarity ladder, strokes, fonts, assets, sizes.
- `reference/components.md` — every component's API + anatomy, colour-spec rules.
- `reference/ux-patterns.md` — screen recipes (shop, inventory, crate/gacha, results, confirm, HUD) + UX rules.
- `assets/icons/` — Gvesster icon pack (420 PNGs) + `README.md` with already-uploaded asset IDs.
  Use these icons instead of emoji. **Never upload assets yourself** (`claude-setup/NO-UPLOADS.md`):
  a missing icon is prepared as a file and the owner uploads it.
- `reference/reference-gallery.md` — 18 analysed reference screens (item shop, gamepass store, gift,
  stats, friend rewards, gift list, starter pack, season pass, free item, new-item toast, floating
  notifications, boosts, forever pack, OP deal, spin wheel, update board, overhead tag, HUD tiles)
  with the kit recipe for each.

**Etalons first:** every window goes through the gate in `etalons/README.md` (measure the layout
etalon → spec card → build in the Studs theme → `ETALON | MINE | OVERLAY` composite → layout diff → owner ok).

Read `design-system.md` + `components.md` before building. Read `ux-patterns.md` and the gallery
when designing a new screen type.

> **Lessons rule:** read this skill's lessons / "Частые ошибки" before a job; add new lessons right after (`claude-setup/LEARNING.md`).

## Workflow

1. **Survey the game first** (`list_roblox_studios`, then search_game_tree / inspect): main
   ScreenGui, any `TemplateGui`, the window/animation modules (UIMotion? legacy UIManager?), remote
   layer, configs. The user may have edited UI you built earlier — re-read the tree before touching
   it and make controllers tolerant of removed optional parts (`FindFirstChild`).
2. **Install / update UIKit** at `ReplicatedStorage.Modules.UIKit` from `kit/UIKit.luau`
   (`multi_edit` with className `ModuleScript`, empty `old_string`; diff first if it exists). In
   edit-mode scripts always `require(UIKit:Clone())` — Studio caches required modules.
3. **Ask before you build** when anything is ambiguous (missing data, entry point, replace vs add,
   theme). **Never delete UI without asking**; back replaced frames up to `ServerStorage.UIBackups`.
3b. **References before building (mandatory).** No reference from the user → first look on
   **https://ui-resources.com/** (the owner's go-to library of Roblox UI resources; its Tips/Docs are
   condensed in `reference/ui-resources-tips.md` — read it before choosing colours) for a matching
   screen/kit/style, then YouTube UI showcases / X posts of similar top games (grab frames), then the local `reference/` gallery, then `roblox-image-gen` for a theme board.
   Don't hunt random sites. Show the user the 1-3 picks and build from the chosen one.
4. **Pick the theme and colours**: `K.SetTheme("Studs" | "Bright" | customTable)` BEFORE building.
   Every colour slot takes a colour spec — role (`"Primary"`), palette name, ONE base colour
   (`"#3BA7FF"` → auto 3-stop ramp), explicit / positioned stops, `{Base=..., Light=, Dark=}`,
   `{Flat=...}`. Never fight the defaults — pass the exact colour the user wants.
5. **Build static UI with `execute_luau`** using the kit. One window per call, windows start
   `Visible = false`, repeatable rows/cards are an invisible child named `Template`.
6. **Finalise studs**: `K.WithVisible(window, function() K.FinalizeStuds(window) end)` (make an
   invisible `Template` visible inside the callback).
7. **Screenshot and iterate** — show only the window you check, restore every Visible/Enabled you
   touched. Edit-mode captures do NOT render ViewportFrames, and a ViewportFrame's `CurrentCamera`
   reference built in Studio can be lost after a reload: frame 3D previews at RUNTIME (create the
   Camera in code) and verify them numerically in a playtest.
8. **Wire a client controller**: fill text from configs, open/close through `UIMotion.Windows`,
   animate through UIMotion. When changing an existing script's source from a plugin script, use
   `ScriptEditorService:UpdateSourceAsync` (plain `.Source =` is ignored for scripts open in an
   editor tab) — `multi_edit` is safe.
9. **Playtest** (`start_stop_play`), drive with `user_mouse_input` on instance paths, read
   `get_console_output`. Note: `execute_luau` on the Client runs in its own module cache — calling
   the game's modules from it does not touch the game's state; drive real buttons instead.
   Don't grant currency / wipe data to test (Studio may write real DataStores); simulate maths
   on the server instead.
10. **Restore the scene**, sync any kit changes back into this skill's `kit/` folder, report what
    was verified and what wasn't.

## Lessons from the user (art-director reviews, Nov 2026)

- **Identify the font before building text** (owner, 2026-12-05, TDS level bar copy). I guessed FredokaOne; the owner saw Montserrat. Run
  `replicate-mode/scripts/study_tools.py font --box ... --text ... --light` (`--light` for white text on dark). It
  ranks Roblox's own fonts from Studio's `content/fonts`. Pick the best **Roblox** face; Segoe and Arial don't exist in
  Roblox. For heavy white HUD numbers with a black stroke, Montserrat Heavy/Black is the usual match, one size smaller
  than FredokaOne at the same height.

- **Always the game's own theme.** Never invent a new theme or font; the existing kit theme and
  header style are the brand. "Think differently" means better layout and spacing, not new looks.
- **References = layout only; look = the one default theme** (owner, confirmed again 2026-12-02).
  References come from many authors with different styles; take structure (grid, lanes, where buttons
  sit, which states exist) and build it in the **Studs** theme (from the Bespoke Stud UI Kit). Never copy
  an author's colours, frame shapes or title treatment. The CTA quests frame is Bespoke too, so its
  1:1 copy already was this theme. New themes only through an element sheet (`etalons/README.md`).
- **Etalon gate, first run (Playtime vs X-24, 2026-12-02):** a `UIGridLayout` placed straight in a
  padded `Body` sizes cells from the unpadded box → wraps to 3 columns; put the grid in an inner
  `Grid` frame (Size 1,1). Cells + gaps must sum ≤ 1 (4×0.24 + 3×0.0125). A button with
  `SizeConstraint = RelativeYY` needs X scale = Y scale. A UIStroke `Border` draws outside the frame —
  for an inner rim shrink the rim frame by the thickness. X-24 headers are smooth (no studs, no
  slash) — but that was the author's look; we rebuild in Studs. Composite: `kit/etalon-compare.ps1`.
- **Mock in Figma first when the layout is new.** You cannot see Studio; Figma screenshots let you
  judge composition. Workflow: `create_new_file` → `create_session` → upload the needed icons from
  `assets/icons/` with `upload_assets` (POST each PNG; retry timeouts — check every returned hash is
  unique) → build with `use_figma` (Montserrat Black/ExtraBold stands in for Gotham SSm, kit
  gradients as linear fills, black OUTSIDE strokes + white inner-shadow highlight) → screenshot →
  fix → screenshot. Then convert Figma pixels to scale fractions and build in Studio with UIKit.
- **Verify numerically in Studio** after building: sibling overlaps, out-of-parent, gaps in px, and
  `TextFits`. Note `TextScaled` forces wrapping — setting `TextWrapped = false` silently turns
  `TextScaled` off. Keep scaling on and cap `UITextSizeConstraint.MaxTextSize` so labels stay on one
  line; give paired buttons the same cap. `TextSize` reads 8 when scaled — don't use it to count lines.
- **Use the header**: put one secondary/monetisation button (Skip, Buy Robux, Info) next to the close X.
- **Locked rewards stay readable**: small lock badge, reward dimmed, never hidden.
- **Generic placeholder content in templates and mocks.** Never use the current game's items,
  currencies or names (no "Rat Ticket", "Cheese"…) in skill templates or training mocks — it
  confuses later work in other games. Use basic stand-ins: coins, gems, potions, levels, spins,
  "Collect 100 coins", "Win 3 rounds", and the generic icons in `assets/icons/README.md` (coin,
  clock, target, dice, potion, upgrade, wheel, lock, check). Real game content only when wiring
  the screen into that game.
- **Theme each window instead of fixed colours.** Headers are not always Violet and Robux buttons
  are not always Pink: pick a header hue for the window (Ocean for quests, Violet for passes,
  Amber for crates…), one accent for its selected/secondary states, and a Robux button colour that
  sits well with that header (e.g. gold on blue). Keep the semantic roles that never move:
  Green = confirm/claim/buy, Red = close, Grey = disabled/claimed.
- **Studs only on big coloured surfaces** (header, large lane/feature tiles, the main CTA). Small
  buttons, tabs, pills, row buttons, icon tiles and progress fills stay clean gradients — remove
  the `Studs` image from their `BG` (`for d in btn:GetDescendants() if d.Name == "Studs" then d:Destroy()`).
- **Don't box a list of boxes.** When rows/cards are already insets, their scroll container stays
  fully transparent (no dark well, no stroke) — a second background behind them is noise.
- **Small things that break-out sell** — an icon overflowing a button corner, a round timer badge
  on the opposite corner, a tinted glow behind the icon. Check clearances numerically after.
- **Card badges ("OP!", "BEST VALUE") are not solved yet**: flat pink boxes look cheap, and the
  shaped badge kit (starburst, ribbon, sash, tab) was rejected too. Leave them off until a new design
  is approved.
- **Money text (approved, optional)**: free-standing Robux / cash amounts use
  `Gradient = "TextMoney"` (green), ExtraBold, black outline 0.10; inside a coloured button keep
  white. Recipe: `ux-patterns.md` → Money text.
- **Rainbow (approved, optional)**: when something should be marked as rainbow — one special /
  limited / OP thing per screen. Palettes `Rainbow` (backgrounds) / `TextRainbow` (text), animated
  with `UIMotion.Gradient.Scroll`, text and background in opposite directions. Recipe:
  `ux-patterns.md` → Rainbow.
- **Halftone / pattern overlays** for surfaces: `reference/halftones.md` (not tested in a screen yet).
- **Center icons in their tiles** (y 0.5) unless a label sits under them inside the tile.
- **Round surfaces with studs**: a UICorner on the BG does not clip the stud image (rectangular
  clip) — make that BG a `CanvasGroup` with `UICorner 0.5`, or a square of studs shows around
  the circle.
- **Screenshot without Figma**: show only the window you check (disable other ScreenGuis, restore
  after), then capture the Studio window from PowerShell (`System.Drawing` `CopyFromScreen` on the
  `RobloxStudioBeta` main window) and Read the PNG; crop + upscale for small HUD pieces.
- **The game's own UIKit may be older than this skill's kit** (no `Surface` / `FancyText`, colour
  names `Green`/`Grey` instead of roles). List its exports first and build with what it has.
- **Figma Starter plan has a daily MCP call limit** — batch Figma work into few calls (build +
  screenshot in one), and when the limit hits, continue in Studio with the settled design.
- **Revive = quick decision**: a compact card or one big button that auto-dismisses; no header,
  no close, no "no thanks".
- Approved screens are master templates — see `reference/ux-patterns.md` (Season / Battle pass,
  Quests, Offer popup / Revive).

### From the X posts review (6.12, vault hub `03 References/X Posts 2026-12-06.md`)
- **Creative custom frames (owner rule):** a frame is themed from the game's world, not a generic box
  that pops in (thief's computer = CRT/console/glitch; comic = halftone + slam title; seasonal = decor
  layer). Choreography and timings: `roblox-ui-motion` → "Creative custom frames".
- **Screen checklist for a simulator** = the 33 frames of AkieDev's Cartoon UI Pack (vault note
  `AkieDev — Ultimate Cartoon UI Pack`): we still miss Don't Leave gift, Welcome Back offline earnings
  (Claim x10 for R$), Summon Weather, Fuse Machine, Friend Rewards, Community Verify, Admin Panel.
- **Seasonal event = decor layer over the existing window** (garland frame, snow caps on tabs and icons,
  seasonal icons), layout untouched (KarmaIsABad Christmas pack).
- **Offer cards:** each pass card in its own colour (gradient + sunray + halftone), icon left, title with
  "!", 2 lines, green R$ button; wide banners with gold corner brackets for the main offers on top
  (maryam_uiux). Battle pass: final-tier column always visible + Premium / Elite bundle offers under the
  grid, leaderboard with a pinned "YOU" row (R9Builds).
- **Proposal ❓ (not tested here): build a new frame in passes**, each checked with a screenshot (imkenz's
  AI tool): 0 three layout concepts from a numbered layout library → 1 grey wireframe on a 20 px grid →
  2-3 palette (header colour + ONE focal colour) → 4 studs overlay 0.3 → 5 effects (stripes, rays,
  exactly ONE shine, selection ring) → 5 text, every label centred → final.

## Non-negotiable style rules

- Scale-only sizing (`UDim2.fromScale`) + `UIAspectRatioConstraint` on every window and on rows sized by width in a UIListLayout — nowhere else (no ARC on grid cells or nested plain frames; see `reference/ui-resources-tips.md` §5).
- Colour: contrast first, one accent for the primary action, dark themes on near-black (never `#000` surfaces), text colours from the contrast grid — `reference/ui-resources-tips.md` §1–4.
- Geometry: AnchorPoint = the corner/centre the element is placed at; nested corners `inner radius = outer − gap`; equal padding on all sides; px→Scale formulas, AutomaticSize SizeConstraint rule, ScrollingFrame `CanvasSize 0 + AutomaticCanvasSize` — `reference/ui-resources-tips.md` §6–13.
  Every `UIStroke` uses `StrokeSizingMode.ScaledSize`.
- Coloured surfaces = white background + vertical `UIGradient` (light → saturated → dark) + bevel
  (outer outline + inner 65%-transparent white highlight); stud overlay only on big surfaces (see
  lessons above).
- Text = Gotham SSm, white, outlined (`UIStroke` 0.08–0.14), `TextScaled` + `UITextSizeConstraint`.
  Heavy for titles/buttons/names, ExtraBold for secondary/rarity, Bold for paragraphs.
  Big headlines/prices/stickers use `FancyText` (gradient fill + dark tinted outline).
- Header colour identifies the window; action colours are semantic ROLES and never change meaning:
  **Primary = confirm/buy/equip, Danger = close/decline, Disabled = disabled/equipped/unselected,
  Secondary/Tertiary = alternative actions, Premium = Robux, Upgrade = levels, Info = neutral**.
- Rarity always uses the rarity ladder (Common grey → Uncommon green → Rare blue → Epic purple →
  Legendary gold → Mythic red, Exclusive pink).
- Close button: Danger-coloured square "X" at the header's right edge on every dismissible window.

## UX rules (short — details in ux-patterns.md)

- One primary action per view, biggest and Primary-coloured.
- Cost on the button (`Subtext = "$750"`); unaffordable = Disabled colour + shake on press, never hidden.
- **Robux prices always show a crossed-out "was" price (real × 1.05–1.15, ending in 9) before the
  real price**, one RichText line with `<s>` — recipe + `PriceText` helper in ux-patterns.md.
  Turn `RichText` on for the button's Title/Subtext after building.
- Feedback within 100 ms (UIMotion handles hover/press/click automatically for every button).
- Gacha: show the exact server odds before purchase (same config module), duplicates spelled out,
  skippable animation, multi-open on one screen.
- Locked items stay visible (veil + "?") with a path to their source.
- Close windows when gameplay starts. Mobile tap targets ≥ ~8% of window height.
- **Mobile first** (80% of daily players, 46% of spend are on mobile): size with Scale, not Offset;
  ~4 buttons on the HUD, ONE big main action bottom-right, secondary buttons inside a menu; keep clear
  of the notch and Roblox's own buttons; giant readable fonts; check in the device emulator.
- **Juice every action**: sound, `+1` floating numbers, small camera shake, fast-fading debris; rising
  pitch on repeated pickups; delay reward reveals (shake ×3 → crack → reveal) instead of instant pop.
- **Player names (owner rule 2026-11-26, very important):**
  - In every mock/template, any label that will show a player name gets the placeholder
    **`OnlyTwentyCharacters`** (exactly 20 chars = Roblox maximum for both username and display name).
    Check it fits. If it doesn't, fix the layout until the 20-char name fits perfectly: widen the box,
    or `TextScaled = true` + `UITextSizeConstraint` (MaxTextSize = the normal size, MinTextSize ≥ ~12)
    so long names shrink and short ones stay normal. Never let it overflow, wrap onto two lines or get
    cut with "…".
  - **Username** (`Player.Name`) is always shown with **`@`**: `@Bacon`. **Display name**
    (`Player.DisplayName`) is shown as is, **without `@`**: `Bacon`. When both are shown (profile,
    trade, gift list): display name big on top, `@username` smaller and greyer under it.

## Code conventions when wiring

Follow the target game's conventions (module layout, comment language, remote wrapper). Server is
authoritative for anything that costs or grants value. Tuning numbers live in config modules shared
by server and UI.

## Частые ошибки (никогда)

Rules from the owner's reviews, format "wrong → right". Add one line per correction.

- Highlights as extra strip frames, helper "Bevel" frames or stroke layers with transparency cuts → ONE bevel UIStroke DIRECTLY on the element (next to its black border stroke; Roblox draws both): `BorderStrokePosition` Inner, `BorderOffset` 0, `Transparency` 0.5, `ScaledSize`, vertical UIGradient tuned to the surface colour. No extra frames.
- Close X: gradient `#F2403F` → `#A80A0E`, inner bevel stroke `#D00D0D` → `#C66062` (dark top, light bottom), thickness 0.05, glyph 55% of the button.
- Price corner as a hard-edged gradient trapezoid → a rotated (55°) green frame with a thin black stroke, clipped by the row (`ClipsDescendants`), `B.PriceWedge`.
- Stud texture large or clearly visible, on every surface → tiny (~1.2% of screen height), barely visible (ImageTransparency ~0.93), only on headers and buttons.
- Text outline that reads as a 3D drop (thin on top, thick below) → nearly even dark outline, only 1–2px heavier at the bottom (small drop on the shadow copy).
- Close X in a "nice" softer red → the reference red exactly (`#D61216` body, `B.C.Close`), same in every frame.
- Adding things the reference does not have (HUD buttons, tabs, currency counter, progress bar, "next reward" timer) or renaming the screen (Daily instead of Playtime) → copy the reference screen: same title, same content, same layout. Practice frames are single frames, not a whole game UI.
- Timer text plus a lock icon on locked cards → timer text only ("Unlock In 15m:12s").
- A "secret ?" card added by habit → no secret card unless the reference or owner asks for one.
- Claimed state as a green veil over the card → (open: try a faded card + check; owner reviews).
- Text UIStroke with the default join → `LineJoinMode = Bevel` on EVERY text stroke (gold standard for game text).
- TextLabel wrapped in a holder Frame of the same size → the TextLabel goes DIRECTLY into its parent (button, card, header, row). No extra hierarchy.
- Hand-placed groups (buttons side by side, tiles, hotbar, tabs, stat rows) → ONE container Frame (or ScrollingFrame if it can overflow) with `UIListLayout` / `UIGridLayout`, `SortOrder = LayoutOrder`, Padding / CellPadding in **scale only**, alignment set so the rest re-centres when one item is hidden (`HorizontalAlignment` / `VerticalAlignment`, `HorizontalFlex` / `VerticalFlex` = SpaceBetween/SpaceEvenly when needed, `UIFlexItem` for a stretching bar). Equal spacing everywhere.
- Bars with labels (XP / level / timers) placed by hand → a row with `UIListLayout` Horizontal, centred: `56%` text → padding → bar → `lv. 25` text.
- One halftone for every style → the pattern that matches the reference; checker styles (Candybox) use the white checker `rbxassetid://4503678079` (Tile) + `UIGradient` Transparency top 1 → bottom 0.
- Icons without rays → almost every icon gets a Sunray (`rbxassetid://72235498269874` or `rbxassetid://134150243579504`) about 1.8× the icon, centred, ZIndex 1–2 BELOW the icon (ScreenGui `ZIndexBehavior = Global` so a child can sit under its parent).
- Header icon built as a button → plain ImageLabel icon + its Sunray.
- One or two strokes on a surface → THREE UIStrokes on every button / card / window / tab: (1) dark border Outer, (2) white rim Outer with `BorderOffset` = border thickness, (3) white Inner, no gradient, ~0.5 transparency (soft, not bright).
- Surfaces without gloss → static gloss ImageLabel `rbxassetid://112589768271794` on every button and header (clipped to the element).
- Square tile buttons (Rebirth, Stats, Index, Backpack, Teleport, Settings): label TextLabel directly in the button, `Size = {1,0},{0.25,0}`, `Position = {0,0},{0.825,0}` (overlaps the bottom edge like the reference).
- Card depth `UIShadow`: `Offset = {0,0},{0.06,0}`, `Spread = {0.03,0},{0,0}`, BlurRadius 0, colour = dark border tint (other elements: tune per element).
- UI built at runtime by a client script (UIKit calls in `Start`) → **frames are pre-made in `StarterGui`** (built once with `execute_luau` in edit mode and saved with the place, `Visible = false`, repeatable cards as an invisible `Template`). The controller only finds them, clones `Template`, fills text and wires buttons. Designers must be able to open and edit the frame in Studio without reading code. Applies even when the game's existing HUD is runtime-built (owner 28.11, inventory v1).
- Gloss / shine / studs / glow sticking out of a header, button or card → every decoration is clipped to its surface (`ClipsDescendants` on the surface or its BG frame; CanvasGroup only for rounded clipping). Check numerically after building: no descendant's AbsolutePosition/Size may cross its surface's bounds (owner 28.11: header shine crossed the header edge).
- Header counters without a label or icon ("1/1", "18/100") → no numbers the player cannot read at a glance; a header pill needs an icon or a word and a reason to exist.
- Simulator controls copied into a non-simulator game (Equip Best, Unequip All, Delete, slot counters) → controls follow the game's genre. One-per-slot loadouts (one sled, one trail) need only EQUIP / EQUIPPED. Deleting owned items is pointless; if items should leave the inventory it is SELL, and only in games with that economy (owner 28.11).
- UI/UX remarks written only into the game note or memory → **every UI/UX lesson goes into this skill immediately** (this list / ux-patterns), then push.
- Rounded corners on bars, backgrounds or tiles in a theme whose surfaces are square (quests 29.11: rounded bonus bar + rounded icon tile in a square Studs window) → **keep the theme's shape language everywhere**: square theme = no UICorner on anything (bars, fills, tracks, pills, badges, icon tiles); rounded theme = the theme's radius everywhere. Never add a UICorner by habit; take corners only from the theme (`UIKit.Theme.Corners`). Check before showing: list every UICorner in the frame.
- Owner-approved frames from live games are the best reference: **Catch the Artist's quest frame (Bespoke kit, bought by the CTA owner) is THE quest window (owner 29.11)** — use the kit builder `roblox-starter-kit/kit/StarterGui/build_quests_frame.luau` (1:1 copy; options: 3 rows / scroll for 5+ / pinned bonus quest). The earlier quest window built from the Figma "Scene / Quests" mock was rejected ("полная хуйня") — do not rebuild it. Rule: when the owner names a live-game frame as the base, copy it 1:1 by serializing the Studio tree, never re-draw it.
