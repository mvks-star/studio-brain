---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/STATUS.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/STATUS.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# roblox-ui-designer: status (2026-11-16)

## Themes (nothing deleted)
| Theme | Where it lives | What it looks like | Proof it works |
|---|---|---|---|
| **Studs** (the ORIGINAL, default) | `kit/UIKit.luau` → `UIKit.Themes.Studs`; `reference/design-system.md` | chunky gradients (light top → saturated → dark), pure black edges, white inner highlight, stud texture, black body @0.5, square, Gotham SSm Heavy | Figma file `CcfzG6M0K4cgZ06QySZLcO` (Season Pass v2, Quests, Offer popups, Ad rewards, Badge library); screenshots in `reference/refs/studs-theme/`; Studio test 2026-11-16: `studs-vs-bright-studio.png` (assets load) |
| **Bright** | `kit/UIKit.luau` → `UIKit.Themes.Bright` | glossy navy body, tinted (dark-shade) edges, rounded corners | `reference/reference-gallery.md` (18 analysed screens) |
| **Brickpop** (new, from post C-15) | `kit/Brickpop.luau` (separate module), `reference/theme-brickpop.md` | square, black borders, inner UIStroke bevel, pale-top gradients, faint tiny studs, Montserrat | Studio test frames + `reference/refs/compare/*` |

Other names for the same things: "Studs" = "TemplateGui look" = "the game's own theme" = "default". "Bright" = "reference pack" = "glossy simulator".

Note: UIKit asset ids (studs texture, slash, shine, icons in `assets/icons/README.md`) belong to the owner's account; in other places/accounts they don't load. Brickpop uses public Creator Store ids instead.

## What the skill can do now
- Build windows in Studio with UIKit (Studs/Bright/custom theme table): Panel (header, icon, title, X, body), Button (text/subtext/glyph/icon), Card (rarity, lock, equipped/level pills, 3D viewport slot), ScrollGrid, TabBar, Inset, Pill, Badge "!", Surface, FancyText, Sticker, ListRow, StatRow, AvatarRow, ProgressBar, HUDTile, BoostIcon, Toast, Sunray, Dimmer.
- Colour specs: roles, palettes, one hex → auto ramp, explicit/positioned stops; rarity ladder; Money text, Rainbow.
- Runtime setters: SetColor, SetEnabled, SetTabSelected, ApplyRarity, SetProgress.
- Approved master templates: Season/Battle pass v2, Quests, Offer popup, Revive, Ad rewards, crossed-out Robux price; drafts: Starter pack, Free gift.
- Screen recipes: shop, inventory, crate/gacha, rewards/daily/playtime, confirm, HUD (`ux-patterns.md`).
- Animate them: hover/press + window Pop via UIMotion (`kit/examples/BrickpopTestController.luau`, verified in playtest).
- Build Brickpop frames (Window, Button, Close, Label with offset-shadow text, Surface + inner bevel stroke, PriceWedge, Progress, Icon) — test frames: Confirm, Troll Players list, Playtime Rewards (12 cards: claim / claimed / locked timer).
- Reference workflow: download post images (fxtwitter), measure with `kit/measure.ps1` (no Python), write `theme-<name>.md`, build, capture Studio with `kit/capture-studio.ps1` (PrintWindow), make reference|result composites, check overlaps / out-of-parent / TextFits / stroke+shadow numerically.
- Animation (roblox-ui-motion / UIMotion): windows open/close (Pop/Rise/Fade), button hover/press/click styles, Pop/Punch/Shake/Shine/Flash/Ring/Confetti/Stagger, ambient Spin/Pulse/Wobble/Turntable, number counters + floating text + progress, gradient Scroll/Spin/Sweep (rainbow), Layout.AutoFit.
- Studio MCP + Open Cloud reference: `claude-setup/tools.md`.

## Left from the UI plan (homework x-inbox, sections C/D/E + decisions U/M/I)
| Item | Source | Status |
|---|---|---|
| Library of independent themes (U1, U2, U4: tokens in kit + own images, U5 hybrid decor images) | C-05 grunge/street, C-10 Christmas shop, C-20 Halloween pixel shop, C-28 cartoony store+HUD, C-23 UI pack | only Brickpop done; C-05 images and video posts not downloaded yet |
| Reward card states incl. Notification/Secret, two locked styles (U7), no "!" badge (U8) | C-06 | partly (Playtime Rewards); C-06 image not downloaded |
| Animations: hover/press + window open via UIMotion for the test frames | original task | done 2026-11-16 |
| Optional modular animation presets (U9), `MOTION.md` with duration/easing tokens (U13) | C-10, C-11, C-20, C-23, B-13 | not done |
| Text-per-character engine: number/text change, `.`/`,` formats, timers, wave, shake, gradient, pauses (M1, M2) | E-01, E-27 | not done |
| `roblox-dialogue` skill on that engine: branches, portraits, letter beep, skip (M3, M4) | E-27 | not done |
| Skill tree kit, GUI only, hexagon nodes (M5, M6, M9) | E-25 | not done |
| Voting widget, super-optional, rate-limited (M7, M8) | E-21 | not done |
| `roblox-icon-maker` skill: Figma → Nano Banana touch-up, Gvesster + Naro style, black-outline + white variant (I1–I4) | D-17, D-18, D-19 | not done |
| Kit cleanup (remove Studs/Bright, rules that fight references) | owner's first task | ON HOLD by owner — do not delete themes |
| Brickpop fixes v5/v6 folded into `kit/Brickpop.luau` | reviews | done (inner-stroke transparency: kit 0.5, Troll frame 0.2 — owner to choose) |
