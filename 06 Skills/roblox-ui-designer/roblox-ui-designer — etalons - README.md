---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/etalons/README.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/etalons/README.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Etalons — layout targets (look = ONE theme)

**Owner 2026-12-02 (overrides the same-day "copy the look" rule):** references come from different
authors with different styles, so a reference gives the **layout** only (grid, what sits where, which
states exist, button order). The **look is always one theme**: the default **Studs** theme (built from
the Bespoke Stud UI Kit — the studio we work with). Never mix authors' looks into one game.
A new theme is made only on purpose, through a sheet (below), never by copying a screenshot.

Layout etalon set: the Stud UI pack screenshots by CfxZidan from X (folder `x24/`, owner 25.11: "almost
ideal" layouts). Written layout rules per screen: `reference/ux-patterns.md` → "Default theme frames".

## Sheets — how themes are made or upgraded (owner's workflow)
1. A reference frame full of stuff → ask the image AI (Gemini) to **split it into an element sheet**:
   every element separately (window, header, close X, buttons per colour, tiles per state, pills,
   bars, text styles).
2. From the sheet either **upgrade the default theme** (add a missing element in Studs style) or build
   a **new theme** element by element. Building from a sheet is ~5× easier than from a busy screenshot.
3. Full Bespoke element sheets (from Catch the Artist, 2026-12-02): `studio-brain/03 References/files/ui/theme-sheets/bespoke-1-windows.png` … `bespoke-4-hud.png` — the default look to match; what UIKit lacks is listed in vault note "Bespoke Default Theme Sheets".
   UIKit sheet: `studio-brain/03 References/files/ui/theme-sheets/studs-default-sheet.png`;
   all themes side by side: `themes-overview.png` (Studs default, Bright, Brickpop, Candybox).
4. **Talking to the owner:** never name a reference by its code ("X-24", "C-28") alone — say what it is
   (author + what pack) and show the picture. Never say "export it" without saying from where.

## The gate (every window, no skipping)
1. **Pick the etalon** from the table below. No row → ask the owner for one; don't build blind.
2. **Measure it first** with `kit/measure.ps1` (`Size`, `Runs`, `Col`, `Row`) and write a spec card
   `specs/<window>.md`: window aspect ratio, header height %, outline px, corner, padding/gaps %,
   tile grid, text size ratios, which element has which ROLE (header, ready, locked, claimed, Robux, close) — no hex, the look
   comes from the theme. Numbers, not adjectives.
3. **Build** with UIKit in the **Studs** theme: proportions from the card, colours from theme roles (Primary = claim, Disabled = locked, Premium/Rainbow = Robux, Danger = close).
4. **Capture** with `kit/capture-studio.ps1`, scale to the etalon's pixel size, make a composite:
   `ETALON | MINE vN | 50% OVERLAY`. Save to `compare/<window>-vN.png`.
5. **Diff by numbers:** re-measure your capture with the same calls. Tolerances: sizes and positions
   ±5%, same tile count and button order. Write the misses as a list.
6. **Fix and repeat** (max 3 rounds), then show the owner the composite. Only the owner's "ok" marks
   the row ✅; the window then becomes a master template in `ux-patterns.md`.
7. **Lesson** — what was off and how it was fixed → "Lessons from the user" in `SKILL.md`.

## Kit windows → etalon
| Kit window | Etalon | Status |
|---|---|---|
| Gifts / Playtime rewards | `x24/04-playtime-rewards.png` | Studs v2 (compare/playtime-studs-v2.png), waiting owner; v1-v3 = author look, rejected rule |
| Spin wheel | `x24/05-spin-wheel-buy-spins.png` | — |
| Shop (gamepasses) | `x24/02-shop-gamepass-cards.png` | — |
| Daily shop | `x24/03-daily-shop.png` | — |
| Quests | Catch the Artist quests frame 1:1 (approved 29.11), alt `x24/07-quests.png` | ✅ CTA |
| Inventory | `x24/09-inventory-pets.png` | — |
| Invite friends / social | `x24/17-invite-friends.png`, `x24/18-free-reward-checkboxes.png` | — |
| Confirm popups | `x24/19-confirm-popups.png` | — |
| Notifications | `x24/01a-hud-notifications.png` | — |
| HUD | `x24/01-hud.png` | — |
| Daily reward (streak), Codes, Settings, Admin | none yet ❓ — ask the owner | — |

## Image themes: one grey master + tint — PARKED (owner 2026-12-02: "без серого", keep files just in case)
For a theme made from image sheets, upload ONE greyscale image per shape, not one per colour; colour it
in Studio with `UIGradient` (or `ImageColor3`) using gradients sampled from the coloured sheets.
Fewer asset ids, less memory, colours editable live, maps onto UIKit colour roles.
Rules proven by `studio-brain/03 References/files/ui/candybox-sheet-request/tint-test-grey-to-green.png`:
- tinting only MULTIPLIES (can't brighten) → the master's fill must be near white (~#E6E6E6 → #FFFFFF);
  a mid-grey master comes out dull;
- checker / streaks in the master stay subtle (±5–8 %), border dark grey (tints into the dark colour border);
- the thin white OUTER rim must not be in the image (it gets tinted) → add it with a `UIStroke`;
- sheet background pure magenta #FF00FF for keying. Prompt: `PROMPT-GREY-MASTER.md` in that folder.
- **First real build (2026-12-02):** Candybox store test in Ragdoll Sledding from 6 grey slices + UIGradient
  (Rotation 90, 3 stops sampled from colour sheets), `ScaleType = Slice`, `SliceScale = 0.45`, Fredoka One text.
  Result: `studio-brain/03 References/files/ui/candybox-sheet-request/test-frame-v1-compare.png`.
  Pipeline that worked: magenta sheet → unmix alpha in Blender Python + vendored Pillow (grey fg over magenta:
  a = 1 − ((R−G)+(B−G))/510, v = G/a — no pink fringe) → connected components → 9-slice margins.
- **Uploading:** Open Cloud POST `/assets/v1/assets` from the Assistant token = 403 (group and user). What works:
  `upload_image` with `http://localhost:<port>/file.png` (serve the folder with a tiny HttpListener) — but it
  uploads as the logged-in personal account, so only with the owner's explicit OK for that batch.
