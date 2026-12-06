---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/reference/analytics-playbook.md"
---
> Снимок `rstudio-skills/roblox-game-growth/reference/analytics-playbook.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Analytics playbook

## 1. Ask the user for these Creator Hub exports (CSV)

Last 28 days unless noted. File names are as Creator Hub exports them.

| Export | Why |
|---|---|
| Daily active users | DAU trend; includes a "Benchmark (Top N experience)" row |
| Average playtime / Total playtime | minutes per DAU, total hours (also has a benchmark row) |
| Average session time | session length |
| New user first session retention | % still playing at each 30 s — the most important curve |
| First play bounce rate (<60s) | instant leavers |
| Day 1 / Day 7 / Day 30 retention | returning players by cohort day |
| Stickiness (DAU/MAU) | habit strength |
| Monthly active users by day; MAU by Country / Age group / Gender | audience, languages |
| Unique users with impressions / with plays (by Source) | discovery funnel per source |
| Users with home recommendation impressions / plays | is the algorithm testing the game |
| Play through rate | impressions → plays overall |
| Payer conversion rate, ARPDAU, ARPPU, Hourly Robux spent | monetization (by Passes / Dev Products) |
| Creator rewards earned | engagement payouts |
| **Custom funnels** (e.g. Tutorial, progression, time rewards) | **where exactly players quit** — always ask by name |

Also ask: daily ad spend (to judge ad ROI), Discord feedback, links to YouTube videos.

## 2. Reading the CSVs

- Timestamps are UTC; the last day is often partial.
- Retention cohorts lag: D7 for a date needs 7 days to exist; zeros at the start = before launch.
- "Teleport" as a play source often means the game's own rejoin/teleport (e.g. a "Rejoin" button
  after winning) — it can be used as a rough count of players who finished a run.
- Sum sources to get shares; compute CTR = plays ÷ impressions per source.

## 3. Formulas

- **CCU ≈ DAU × avg playtime minutes ÷ 1440.** Validate against the live `playing` count.
- Target CCU → required DAU × minutes: 500 CCU = 720k minutes/day (e.g. 30k × 24 min);
  1,000 CCU = 1.44M; 5,000 = 7.2M.
- Daily revenue ≈ ARPDAU × DAU; payers ≈ payer conversion × DAU.
- Half-life of a new session = time where first-session retention crosses 50%.
- Language share = sum MAU of countries per language ÷ total MAU.

## 4. Rules-of-thumb benchmarks (not official — say so)

| Metric | Weak | Healthy |
|---|---|---|
| D1 retention | < 10% | 15–25%+ |
| D7 retention | < 2% | 5%+ |
| Stickiness DAU/MAU | < 15% | 20%+ |
| Still playing at 5 min (new users) | < 50% | 70%+ |
| Bounce < 60 s | > 25% | < 15% |
| Like ratio | < 75% | 85%+ |
| Search CTR | < 2% | 4%+ |

Also compare with direct competitors' public numbers (like ratio, CCU/visits, server size).

## 5. Metric → likely cause → first hypothesis

| Symptom | Likely cause | Hypothesis to test |
|---|---|---|
| High bounce < 60 s | title/icon promise ≠ first screen; load time; confusing spawn | Make the first 30 s match the title; instant first action |
| Smooth fast decay in first 5 min | weak hook, no feedback, no tension early | Reward in first 30 s, threat/tension by 60–90 s, visible progress counter |
| Cliff at minute N | a specific wall (price, hard puzzle, death) | Find the funnel step at N; soften it |
| Low D1 with OK sessions | nothing to come back for | Daily streak shown on join, quests, unlock tomorrow, notifications |
| Low D7 | no long-term goal | Progression (classes/skins/chapters), weekly quests, social flex |
| Short sessions | loop ends / repeats | Replayable rounds, random events, harder modes |
| Search impressions high, CTR low | title/icon | Keyword in title, icon from best ad creative, A/B test |
| Home rec impressions rising | algorithm is testing | Retention now decides; don't ship risky changes without testing |
| Ads = most traffic, D1 low | paying for one-visit players | Pause/cut ads until D1 healthy |
| Payers < 0.1% | no cheap entry, no pain-point product | Loss-leader starter pack, consumables, prompts at pain moments |
| Many non-English players | text not translated | Enable auto-translate; route code-set text through Translator |

## 6. Public APIs (no auth)

Open the API origin in the browser first (cross-origin fetch from another site fails).

- Game info: `https://games.roblox.com/v1/games?universeIds=<id>` → playing, visits, maxPlayers,
  favoritedCount, created, updated (updated changes on publish — useful to tell if a build is live).
- Votes: `https://games.roblox.com/v1/games/votes?universeIds=<id1,id2,…>`
- Servers: `https://games.roblox.com/v1/games/<placeId>/servers/Public?limit=100` → per-server players, ping.
- Search competitors: `https://apis.roblox.com/search-api/omni-search?searchQuery=<q>&sessionId=x&pageType=all`
  → collect `universeId`s, then batch them into the games + votes endpoints.
- Place → universe: `https://apis.roblox.com/universes/v1/places/<placeId>/universe`.

Competitor table columns: rank in search, name, playing, visits, favorites, max players, created,
updated, like %, vote count. Read top competitors' descriptions for features and update cadence.

## 7. Funnel design (what to log)

- One onboarding funnel with every early milestone in order (spawn, tutorial done, first reward,
  first key/upgrade, … win) via `AnalyticsService:LogFunnelStepEvent` — step names must match
  what actually happened (a wrong label makes the funnel useless).
- `LogCustomEvent` for run time, deaths per run, purchases offered vs accepted.
- `LogEconomyEvent` for soft-currency sources/sinks.
- After shipping: wait 3–4 days, export again, compare to the saved baseline.
