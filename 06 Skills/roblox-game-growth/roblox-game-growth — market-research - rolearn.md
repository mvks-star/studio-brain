---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/market-research/rolearn.md"
---
> Снимок `rstudio-skills/roblox-game-growth/market-research/rolearn.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# RoLearn (rolearn.dev): trend reports and genre write-ups

Checked 2026-11-03. Part tracker (live CCU from public APIs every 5 min, 14-day forecasts,
"Game DNA" classification), part **editorial**: long trend reports per genre, quarter and topic.
Free to read; developer tools (audience heatmap, launch timing, genre heatmap) sit behind plans.
It's a JavaScript app, so read it in the browser pane, not with curl.

## The reports, the main reason to use it

Index: `https://rolearn.dev/trend-reports/`. Topics seen on 2026-11-03:

| Report (slug under `/trend-reports/`) | Use it for |
|---|---|
| `roblox-horror-genre-market-report-2026` | Horror sub-genres (co-op, escape room, survival, backrooms, jumpscare, tycoon hybrid) with typical CCU, D7, monetization, competition; **seasonality** |
| `roblox-seasonal-events-impact-report` | CCU multipliers around holidays, 9 seasonal windows. **Plan launch and update dates with it** |
| `roblox-search-trends-what-players-search` | How search drives discovery and naming |
| `emerging-roblox-game-genres-q2-2026`, `genre-shift-2026-predictions` | Forward-looking genre bets |
| `q1-2026-market-trends`, `q2…q4-2025-market-trends`, `2025-annual-review` | Quarter-by-quarter genre shifts |
| `roleplay-vs-simulator-genre-comparison-2026` | Genre head-to-head |
| `roblox-mobile-gaming-trends-2026` | Device mix, mobile-first genres |
| `roblox-youtube-tiktok-content-trends-2026`, `roblox-content-creator-landscape-2026` | Which games get video coverage |
| `roblox-monetization-trends-devex-creator-rewards`, `roblox-ugc-…` | Money and UGC |

Other pages: `/insights/`, `/case-studies/`, `/guidance/`, `/news/`, `/discover/trending/` (live
movers), `/discover/genres/` (live CCU per genre, top 5 games), `/discover/dna/` (games broken
into mechanics).

## How much to trust it

- Reports give **context and hypotheses, not data.** Many were published the same day
  (2026-03-06) with round, unsourced figures. Example: the horror report says horror holds
  "~200K combined CCU", while RoTerminal's Horror game type showed ~670K on 2026-11-03.
- Use a report's *direction* (seasonality, which sub-genres retain or monetize better), then check
  the numbers on RoTerminal / RoWatcher / CCUCheck before putting them in a plan.
- The live pages use the same public Roblox APIs as the others; revenue is a model ("use
  directionally").

## Takeaways worth checking for horror / escape games (from the 2026 horror report)

- **Seasonality:** relative horror CCU index Jan–Feb 0.7×, Mar–May 0.85×, Jun–Aug 1.2×,
  **Sep–Oct 3.0× (Halloween)**, Nov–Dec 1.4×. Launch horror in early September. Expect a drop
  after Halloween that isn't your fault; compare week-over-week against horror rivals, not
  against October.
- Escape-room horror: low D7 (~4%) and monetization through **hints and skips**. Survival horror
  and horror-tycoon hybrids retain better (14–15% D7) through progression and upgrades.
- Top horror games ship a chapter, map or event every 4–6 weeks, are multiplayer-first, and
  court video creators.
