---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-game-growth/market-research/README.md"
---
> Снимок `rstudio-skills/roblox-game-growth/market-research/README.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Market research: third-party Roblox trackers

Use these to judge a **game idea** before building it, to size a **niche**, to read **competitors**,
and to predict whether a **fresh game** will take off. Creator Hub only shows your own game.
These sites show everyone's, from public Roblox data.

Checked on **2026-11-03**. Sites change fast: re-check an endpoint before trusting it, and date
every number you quote.

| Site | Use it first for | Access | Guide |
|---|---|---|---|
| **RoTerminal** (roterminal.co) | **One game in depth**: estimated daily players, session length, percentile vs its sub-genre, nearest rivals, store prices, badges, peak hours. Plus fine-grained **game types / themes / searches / words taking off** | Pages are server-rendered: `curl` + grep works. Screener, Robux and returning players need sign-in. No public API | [[roblox-game-growth — market-research - roterminal|roterminal.md]] |
| **RoWatcher** (rowatcher.com) | **The market**: genre opportunity scores, revenue per 1K CCU, trend tracker, emerging games, breakout score with a published track record, remake candidates | JSON API at `/api/v1`, works without a key (≈500 req/day) | [[roblox-game-growth — market-research - rowatcher|rowatcher.md]] |
| **CCUCheck** (ccucheck.com) | **Fast lookups and history**: search, hourly CCU history (30 days free), Roblox chart positions, "found early" track record, rising words in new game names | JSON API + `.md` pages + MCP server, no key (60 req/h) | [[roblox-game-growth — market-research - ccucheck|ccucheck.md]] |
| **RoMonitor Stats** (romonitorstats.com) | **Big competitors over time**: 14-day session length, daily visits, last release date, Roblox charts, platform-wide average session | Browser only (JS pages). Small games aren't tracked unless someone requests them | [[roblox-game-growth — market-research - romonitor|romonitor.md]] |
| **RoLearn** (rolearn.dev) | **Trend reports**: per-genre write-ups (sub-genres, D7, monetization), seasonality, quarterly genre shifts, search and content trends | Browser only. Editorial: use for direction, verify numbers elsewhere | [[roblox-game-growth — market-research - rolearn|rolearn.md]] |

The methods that use them:
- [[roblox-game-growth — market-research - idea-validation|idea-validation.md]]: idea scorecard and launch prediction.
- [[roblox-game-growth — market-research - trends|trends.md]]: trend analysis, which page answers which question.

## Which one to open

- "Is this idea any good?" → RoWatcher genre + trends, RoTerminal game types/themes/searches,
  then the 5 closest games on RoTerminal. Score with idea-validation.md §2.
- "Our game launched N days ago, will it take off?" → RoTerminal game page (daily players,
  session percentile), CCUCheck history (hourly curve), RoWatcher breakout score.
  Predict with idea-validation.md §3.
- "Who are our competitors and how do they do?" → CCUCheck `search`, then each one on RoTerminal
  (session, benchmarks, store) and the badges API (completion rate, see below).
- "What is trending this week?" → RoTerminal Rising / New / Words taking off, CCUCheck name trends
  and movers, RoWatcher emerging and breakout lab. Full map: [[roblox-game-growth — market-research - trends|trends.md]].
- "When should we launch or run an event?" → RoLearn seasonal and genre reports, then
  RoTerminal "When people play".

## Accuracy: calibrated on our own game (Cheese [Horror], 2026-11-03)

Compare against Creator Hub numbers whenever you have them; these are estimates from public data.

| Metric | Site said | Creator Hub said | Read it as |
|---|---|---|---|
| Daily players | RoTerminal 11,079 (Mon Nov 3) | 9.5k–16.5k (Oct 17 – Nov 1) | Right order of magnitude, ±30% |
| Session length | RoTerminal 8.8 min | 7.9 min avg session, 9.6 min per DAU | Close (±15%) |
| Revenue | RoWatcher $19/mo, "low confidence", "no gamepasses found" | ARPDAU 0.03–0.12 R$ → ~$40–150/mo | Small games: off by 2–10×. Treat as tier, not number |
| CCU | All three within ±5% of each other | — | Reliable (it's Roblox's own `playing`) |
| Genre | RoWatcher: Survival / Escape. CCUCheck: Horror | — | Roblox's genre field is coarse; RoTerminal "game types" are tag-based and better for niche size |

**Genre trap:** RoWatcher's "Horror" genre shows only ~2k CCU because most horror games are filed
under Survival / Adventure. RoTerminal's *Horror* game type shows ~670k. Size niches by
RoTerminal game types / themes or by summing the competitors you found, never by Roblox's genre field.

## Free public Roblox endpoints that complete the picture

- **Badges = a free funnel for any game.**
  `https://badges.roblox.com/v1/universes/<universeId>/badges?limit=100&sortOrder=Asc`
  - `pastDayAwardedCount` of the "welcome/start" badge ≈ **new players yesterday**.
  - The ratio of an "ending/win" badge to the start badge ≈ **completion rate**.
    Example (2026-11-03): Cheese Start 11,932/day, The End 490/day → **4.1%** of new players finish.
  - Middle badges (stage/room badges) show where a competitor loses players.
- Game, votes, servers, search, place→universe: see `../reference/analytics-playbook.md` §6.

## Quick calls (Git Bash / curl)

```bash
# CCUCheck: find games by name (place ids, players now, likes %)
curl -s -A "rstudio-skills/1.0" "https://ccucheck.com/api/v1/search?q=cheese%20escape"
# CCUCheck: one game as readable text (players now, 7/30-day averages, peak, found-early)
curl -s "https://ccucheck.com/games/<placeId>.md"
# CCUCheck: hourly history, last 7 days
curl -s -A "rstudio-skills/1.0" "https://ccucheck.com/api/v1/games/<placeId>/history"
# RoWatcher: game record (genre, subgenre, breakoutScore + signals, revenueEstimate, genrePercentile)
curl -s "https://rowatcher.com/api/v1/games/<universeId>"
# RoTerminal: game page with embedded data (daily players, session, benchmarks, rivals, store)
curl -s -A "Mozilla/5.0" "https://roterminal.co/g/<universeId>" -o rt.html
grep -o '"note":"[^"]*"' rt.html | sort -u        # what each block means
# Badges funnel
curl -s "https://badges.roblox.com/v1/universes/<universeId>/badges?limit=100&sortOrder=Asc"
```

RoTerminal and RoWatcher take the **universe id**; CCUCheck takes the **place id** (the number in
the roblox.com/games link). Convert with
`https://apis.roblox.com/universes/v1/places/<placeId>/universe`.

In the browser pane, some pages render slowly while the pane is hidden. Prefer the API and `.md`
pages; take a screenshot to force a render if `get_page_text` shows only "Loading".
