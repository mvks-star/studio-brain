---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/market-research/ccucheck.md"
---
> Снимок `rstudio-skills/roblox-game-growth/market-research/ccucheck.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# CCUCheck (ccucheck.com): fast lookups, history and charts

Checked 2026-11-03. It's the easiest site to script: it has a JSON API, plain-text `.md` pages,
a CLI and an MCP server. Its ids are **place ids** (the number in roblox.com/games/<id>).

## Access

| Way | Limit | Notes |
|---|---|---|
| JSON API `https://ccucheck.com/api/v1` | No key: 60/hour (20/min); free key: 1,000/day | Send a `User-Agent` naming your app. Every answer has `data`, `link`, `as_of` |
| Plain text `https://ccucheck.com/games/<placeId>.md` | same | Players now, 7- and 30-day average and peak, 30-day change, likes, favorites, found-early date |
| OpenAPI `https://ccucheck.com/api/v1/openapi.json` | | All endpoints |
| AI notes `https://ccucheck.com/llms.txt` | | Site map for agents |
| CLI `npx ccucheck "<name>" --json` | | Needs Node |
| MCP `https://apps.ccucheck.com/mcp` (no sign-in) or `https://ccucheck.com/mcp` (account, 100 calls/day free) | | Can be added to Claude Code as an MCP server if the user wants |

Endpoints: `/search?q=`, `/games/{id}`, `/games/{id}/history` (hourly; `players`, `peak`, `low`
per hour plus a summary), `/games/{id}/changes`, `/compare`, `/rising?period=day|week`, `/top`,
`/charts`, `/found-early`.

History: 30 days free; daily data since 21 Feb 2026, hourly since 7 Jun 2026.

## Pages

| Page | Use |
|---|---|
| `/charts` | **Roblox's own sorts** (Top Trending, Up-and-Coming, Top Playing Now, Top Earning, Top Revisited, Fun with Friends, Top Rated, Top Paid Access) and Trending per genre. Being on Up-and-Coming = the algorithm is testing the game |
| `/movers` | Biggest gainers and losers |
| `/name-trends` | **Words rising in new game names** (last 30 days, 10+ players): new games using the word, share change, players now, 12-week sparkline. Tabs: Rising / Most used / Most players / Fading. Spots "Steal a…", "Don't…", "Ragdoll…" waves early |
| `/genres` | Genre view |
| `/finder` | Filter games |
| `/compare` | Side by side |
| `/track-record` ("Found early") | Games found under 200 players that later passed 5,000. **Days to peak for those breakouts: 14–72, most 20–35.** Use as the time window for "will it take off" |
| `/new-games` | New finds (Studio plan shows them the day they're found) |
| `/reports/roblox-weekly` | Weekly summary of games gaining players |

## Gotchas

- `category` here can differ from RoWatcher's genre (Cheese is "Horror" here, "Survival / Escape"
  on RoWatcher). Don't mix their genre numbers.
- `found_early` is set when CCUCheck caught the game small. That alone isn't a prediction; check
  the history slope.
