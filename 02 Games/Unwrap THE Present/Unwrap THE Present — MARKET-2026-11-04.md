---
type: source
tags: [snapshot, unwrap-the-present]
status: snapshot
updated: 2026-11-20
source: "r-projects/Unwrap-the-Present/MARKET-2026-11-04.md"
---
> Снимок `r-projects/Unwrap-the-Present/MARKET-2026-11-04.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Unwrap THE Present]] · Репозиторий: [[r-projects]]

# The "giant task" incremental wave: market check, 2026-11-04

> Read on **2026-11-04, ~18:00–18:30 UTC** from RoWatcher, CCUCheck, RoTerminal and the public
> Roblox APIs. Method: `roblox-game-growth/market-research/` in rstudio-skills.
> "$ / month" figures are RoWatcher's estimates (confidence med–high for these games). Use them to
> compare games, not as real income.

## 1. The format

Every game in the wave has the same shape:

1. **One absurd, giant task**, and the title says it ("Clean the Moon", "Peel THE Potato", "Chop A Forest").
2. **Loop**: collect → sell → upgrade the tool, the bag and your speed → buy helpers that work for you → new zones.
3. **End goal**: finish the task or find the hidden thing (the needle, the tunnel out of prison).
4. **Places**: a **lobby place** plus one or more **run places** (from `develop.roblox.com/v1/universes/<id>/places`):
   - Leaves: "Game".
   - Chop A Forest: "The Forest".
   - Moon: "Moon", "Mars", "[HARD] Moon", "[HARD] Mars".
   - Prison: "Prison (Game)".
   - Needle: Chapters 1–5.
5. **Meta progression** (Punch Out Of Prison, as written in its description): team runs of up to 5 players; 💎 gems for every
   escape buy gloves, hit effects, classes and emotes; "THE GYM" gives permanent upgrades;
   Easy/Normal/Hard modes; chapters as updates.

## 2. The games (2026-11-04)

| Game | Created | Peak CCU (date) | CCU now | Likes | Avg visit | Est. $ / month | State |
|---|---|---|---|---|---|---|---|
| Clean all the Leaves | 2026-07-21 | 152,384 (Aug 29) | 2,531 | 86% | 15 min | n/a | Fading (−41% w/w) |
| Search For The Needle | 2026-08-23 | 85,863 (Sep 13) | 2,758 | 95% | 13 min | $188k | Fading (−59% w/w) |
| Chop A Forest | 2026-09-21 | 74,745 (Oct 17) | 8,603 | 93% | 20 min | $223k | Fading (−54% w/w) |
| Peel THE Potato | 2026-09-21 | 35,129 (Oct 8) | 4,736 | 94% | 8 min | $174k | Fading (−37% w/w) |
| Cut a Rock | 2026-09-14 | n/a | 17,235 | 94% | 21 min | $288k | **Growing +1049% w/w** after an update |
| Clean the Moon! | 2026-10-12 | 19,324 (Nov 2) | 15,664 | 94% | 22 min (top 10%) | $72k | Growing (+296% w/w) |
| Punch Out Of Prison | 2026-10-16 | 13,216 (Nov 1) | 8,511 | 84% | 12 min | $88k | Growing (+769% w/w) |
| Depth Incremental | 2026-10-08 | n/a | 22,758 | 96% | 29 min (top 3%) | $176k | Growing (+298% w/w) |

Other games in the wave with 3k+ CCU (RoWatcher subgenre "Incremental Simulator", top 500 by players):
- Cook the Chicken (13.7k, 78% likes, $7k)
- 1M Clicks To Escape (10.4k)
- Net a Fish (5.4k)
- Lumber Empire (5.6k)
- Escape Prison with a Toothpick (3.6k)
- Find Animal Bones (3.6k)
- Pave the Road (3.8k, 78% likes)
- Renovate A House (3.2k)
- Sweep The Moon (3.6k, an obvious copy of Clean the Moon)
- Melt All The Ice (2.9k, 97% likes)

## 3. What it tells us

- **Lifecycle.** Peak comes **17–39 days after creation**: Peel 17, Needle 21, Chop 26, Leaves 39.
  Then the game falls to **10–15% of peak within ~4 weeks** unless an update lands. Cut a Rock jumped
  +1049% in a week after an update. Chapters and HARD modes are what keep these games alive.
- **New games still break in.** In October: Moon 19k, Punch 13k, Depth 23k. The wave is mature, not dead.
  It's crowded, so the idea has to be new and the quality high.
- **The bar is 93–95% likes and 13–22 min visits.** Sloppy entries get 78% likes (Cook the Chicken,
  Pave the Road) and earn almost nothing, even with traffic.
- **Money comes from game passes.** Chop A Forest has 22 passes up to 1,999 R$. Moon has 13, up to 699.
  Needle and Peel have 6–9 passes up to 499. Rivals sell 2× money, auto-collect, a bigger bag and helpers.
- **Taken themes:** cleaning (Leaves, Moon, Sweep the Moon, Clean Everything, Popcorn, Painting,
  House), wood, rocks, digging, food, prison escape, melting ice, draining a lake.
- **Free theme:** "unwrap", "present" and "gift" have no giant-task game. CCUCheck search on
  2026-11-04 found only "Unwrap Chocolate Bars ASMR" (9 CCU) and unrelated present games
  (delivery, tycoon, steal).

## 4. Why "Unwrap THE Present" (idea scorecard, idea-validation.md §2)

| Criterion | Score | Why |
|---|---|---|
| Demand | 3 | The wave holds 100k+ CCU across its games |
| Momentum | 2 | New entrants still rise, but the first games are fading |
| New games break in | 3 | 4+ October launches passed 10k |
| Openness | 3 | No dominant game; many at 3–20k |
| Engagement | 3 | 13–22 min typical visit |
| Money | 3 | Gamepass-heavy, 199–1,999 R$ |
| Our edge | 3 | A theme nobody has, a "what's inside?" mystery, and Christmas timing |
| **Total** | **20 / 21** | Build it |

**Timing:** ship around **2026-11-19/20 (Thu/Fri)**. The 17–39 day peak window then lands on
**Dec 6 – Dec 28**, during the winter break. In January we rename it to "Unwrap THE Mystery Box" and keep the systems.
Re-check the wave (this table) on ~2026-11-18 before launch.
