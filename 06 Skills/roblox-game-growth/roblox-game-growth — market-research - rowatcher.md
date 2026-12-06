---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/market-research/rowatcher.md"
---
> Снимок `rstudio-skills/roblox-game-growth/market-research/rowatcher.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# RoWatcher (rowatcher.com): the market and genre tool

Checked 2026-11-03. Free. No account needed for 90 days of history; a free account adds 1 year.
It tracks CCU, visits, likes, favorites and game passes from public Roblox endpoints. A full scan
runs about every hour; genre stats refresh every 30 min.

## API (no key needed in practice; documented limit 500/day without key, 1,000/day with a free key)

Base `https://rowatcher.com/api/v1`. `:slug` accepts the **universe id**.

| Endpoint | Gives |
|---|---|
| `/games?sort=playing\|visits\|favorites\|likeRatio&genre=<name>&pageSize=100&page=N` | Games list per genre |
| `/games/:id` | Everything on one game. Key fields below |
| `/games/:id/history?from=ISO&to=ISO` | CCU + visits snapshots (~5 min apart) |
| `/games/:id/changes?field=name\|description\|thumbnailUrl` | Name, description and thumbnail changes with dates. **See what a rival renamed and when** |
| `/creators`, `/creators/group/:id` | Studios and their portfolios |
| `/charts` | Current Roblox algorithm charts |
| `/trends?limit=N` | Trend definitions (keywords, category: meme / theme / mechanic / IP) |
| `/platform/ccu?range=24h\|7d\|30d\|90d` | All of Roblox CCU |

Key fields of `/games/:id`:
- `genre`, `subgenre`: Roblox's taxonomy (e.g. Survival / Escape).
- `breakoutScore` 0–100 and `breakoutSignals`: `ccuVelocity`, `likeRatioTrend`,
  `visitAcceleration`, `algorithmAppearances`.
- `algoReach`, `isSponsored`: is Roblox recommending it, is it running sponsored ads.
- `genrePercentile`, `peakRatio`, `retentionRatio`, `favConversion` (favorites ÷ visits).
- `revenueEstimate.{low,expected,high}` + `confidence`. **Low confidence = don't quote the number.**
- `ccuDelta_24h`, `ccuDeltaPercent_24h`.

## Pages

| Page | Use |
|---|---|
| `/genres` | **Genre Observatory**: CCU per genre, 7/30/90-day change, **Opportunity score** (scale + openness + growth + revenue), est. monthly revenue, **revenue per 1K CCU**, avg revenue per game, top game, "concentrated market" flag |
| `/genres/<name>` | One genre in depth |
| `/trends` | **Trend tracker**: themes and mechanics (Backrooms, Sushi service, Steal a…) with CCU, weekly change, game count, platform share, breakouts. Rising / Emerging / Cooling |
| `/emerging` | Games under ~7 days old gaining traction, with Breakout and Launch scores |
| `/breakout-lab` | Games with early viral signals. **Publishes its track record**: on 2026-11-03, score 60–79 → 28% reached a milestone, 40–59 → 10%, 20–39 → 4% (30 days). Use those as base rates |
| `/remake-candidates` | Old games still holding players, with est. revenue: proven concepts to rebuild with modern quality (the masterclass "absent developer" play) |
| `/intelligence/market-map` | Growth vs size scatter (sign-in) |
| `/intelligence/forecasts` | CCU forecasts with confidence bands (sign-in) |
| `/algorithm` | Which games the algorithm is pushing (sign-in) |
| `/mechanics` | Games by mechanic (sign-in) |
| `/compare` | Side-by-side games |
| `/calculators` | DevEx, game pass net, Creator Rewards |
| `/games/<universeId>/<slug>` | Game page: ranks across Roblox and in genre (CCU, like ratio, revenue), breakout signals, revenue estimate, similar games by genre and size |

## How to read the genre numbers

- **Opportunity score** rewards growth and openness. A genre with +2,000% growth from a tiny base
  (Horror at 2k CCU on 2026-11-03) scores low because the base is small, *and* because Roblox's
  genre field is coarse. Cross-check with RoTerminal game types.
- **Revenue per 1K CCU** compares how well genres monetize the same audience.
  On 2026-11-03: Simulation $15.2K, Survival $13.4K, Action $11.7K, Roleplay $7.5K, RPG $7.2K.
- **Avg revenue per game** is dragged down by thousands of dead games. Use it only to compare genres.
- "Concentrated market" means a few games hold most players: hard to enter unless you have a clear
  twist the leader lacks.
