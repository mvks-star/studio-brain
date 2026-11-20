---
type: source
tags: [snapshot, r-projects]
status: snapshot
updated: 2026-11-20
source: "r-projects/README.md"
---
> Снимок `r-projects/README.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[r-projects]] · Репозиторий: [[r-projects]]

# r-projects

Private notes for our Roblox games: what each game has, its analytics snapshots and the growth plan.
One folder per game.

| Game | Folder | Status | Last snapshot |
|---|---|---|---|
| 🎃Cheese [Horror] 🧀 | [`Cheese-Horror/`](Cheese-Horror/README.md) | Live, peak CCU 217 (Nov 5) → 275 (Nov 6), ~14–17k DAU | 2026-11-06 (Open Cloud), 2026-11-03 (market) |
| Unwrap THE Present! 🎁 | [`Unwrap-the-Present/`](Unwrap-the-Present/README.md) | Lobby built (no scripts). Launch postponed 2026-11-14: skills first (was 2026-11-19/20) | 2026-11-04 (market) |
| Cheese Chase | [`Cheese-Chase/`](Cheese-Chase/README.md) | Folder started 2026-11-14, no notes yet | n/a |
| 🎨 Catch the Artist! | [`Catch-the-Artist/`](Catch-the-Artist/README.md) · [architecture](Catch-the-Artist/ARCHITECTURE.md) · [P0 list](Catch-the-Artist/TODO-growth.md) | Live, sliding: DAU 54k → 25k (Oct 27 → Nov 16), peak CCU ~400, D1 ~8%, no publish since Oct 24–25 | 2026-11-18 (Open Cloud) |

## Ideas (not built)

| Idea | Folder | Score | Checked |
|---|---|---|---|
| Own a Word / Займи Слово | [`Ideas/Own-a-Word/`](Ideas/Own-a-Word/README.md) | ~17/21 | 2026-11-11 |
| Word Siege | [`Ideas/Word-Siege/`](Ideas/Word-Siege/README.md) | ~14/21 | 2026-11-11 |

Reference games and the market check behind them: [`Ideas/README.md`](Ideas/README.md).

## Folder layout (per game)

```
<Game>/
  README.md                 what the game is, mechanics, monetization, analytics snapshot
  TODO-growth.md            prioritized plan to grow players and revenue
  analytics/<YYYY-MM-DD>/   raw Creator Hub CSV exports from that day (never edit, only add)
```

## Rules

- **Every number has a date.** A snapshot is true for the date in its heading, not after.
  Add a new dated section or folder instead of overwriting old numbers.
- Plans are built with the `roblox-game-growth` skill
  ([mvks-star/rstudio-skills](https://github.com/mvks-star/rstudio-skills/tree/main/roblox-game-growth)):
  find the bottleneck with `CCU ≈ DAU × minutes per DAU ÷ 1440`, then fix in the order
  **broken → first minutes → come back tomorrow → discovery/translation → money**.
- This repo has revenue and buyer data: keep it private.
