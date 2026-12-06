---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/market-research/romonitor.md"
---
> Снимок `rstudio-skills/roblox-game-growth/market-research/romonitor.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# RoMonitor Stats (romonitorstats.com): the long-standing tracker

Checked 2026-11-03. The oldest of these sites and the one other trackers cite (RoWatcher uses it
as a revenue source). Run by Silicon Digital Group. Free to read; owners can sign in and connect
their game for private charts. There's a Chrome extension that adds stats to roblox.com pages.

## What's public

| Page | Gives |
|---|---|
| `/experience/<placeId>/` | CCU now, lifetime visits, **session length** (14-day chart + average), rating %, genre (Roblox's, e.g. Survival > Escape), release date, **last release date** (when the game was last published), daily visits chart, CCU 14-day avg / range peak / all-time peak. Daily, hourly and half-hourly views |
| `/charts/` | **Roblox's own sorts** with total players per sort: Top Earning, Top Playing Now, Most Popular, Top Revisited, Trending in <genre>, Up-and-Coming, Fun with Friends, Top Rated, Top Paid Access |
| `/platform/` | All of Roblox: CCU history, all-time peak, average CCU, **average session length on the platform** (10.9 min on 2026-11-03, a good baseline), Fortnite for comparison |
| `/leaderboard/active/` | Top games by CCU |
| `/top-developers/`, `/community/<groupId>/`, `/user/<id>/` | Studios and their portfolios |
| `/branded/`, `/concerts/` | Brand activations and concerts |
| `/devex-calculator/` | Robux → USD |

Locked unless you own the game: **Avg revenue per DAU, Retention**, and the Acquisition /
Monetization / Performance tabs. For your own game, Creator Hub has the same and better.

## Gotchas

- **Small games aren't tracked automatically.** Cheese [Horror] (~150 CCU) showed "isn't
  currently monitoring this experience"; adding it needs a signed-in request. For games under a
  few hundred CCU, use RoTerminal / CCUCheck instead.
- No public API; pages render with JavaScript (curl returns only the shell). Read it in the
  browser pane.
- The Top Earning chart showed old seasonal names (an April Fool's title in November). The ranks
  are current but the names can be cached. Check names on roblox.com.
- Cookie banner: choose **Reject All**.

## Best uses

- **Session length of big competitors** over 14 days (e.g. Cheese Escape [Horror]: 9.37 min avg on
  2026-11-03). Compare with RoTerminal's session for the same game when you need a second opinion.
- **"Last Release"** shows how often a rival ships updates. Pair it with its CCU chart to see
  whether updates move players.
- **Platform average session (≈11 min)** as a baseline when RoTerminal has no sub-genre percentile.
