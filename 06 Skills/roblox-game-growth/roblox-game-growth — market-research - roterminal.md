---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/market-research/roterminal.md"
---
> Снимок `rstudio-skills/roblox-game-growth/market-research/roterminal.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# RoTerminal (roterminal.co): the main per-game tool

Checked 2026-11-03. Free to read. Sign-in unlocks the Screener, watchlists and some charts
(Robux, players returning). The paid tier is an AI assistant ("RoBot"). You don't need it.

## Game page: `https://roterminal.co/g/<universeId>`

It redirects to `/g/<universeId>-<slug>`. This is the best single page for judging a game from outside.

| Block | What it tells you | How to use it |
|---|---|---|
| **Players**, vs this time last week | CCU now and its weekly change | Week-over-week beats day-over-day; days have weekly cycles |
| **Peak** (today / all-time, distance from high) | Is it still climbing or decaying | A game 60%+ below its high with no update is fading |
| **Growth** | Last 7 days vs the 7 before | The momentum number for predictions |
| **Daily players** (estimate) | ≈ DAU, plus same day last week | ±30% on our game. Use with `CCU ≈ DAU × min ÷ 1440` |
| **Session length**, dotted line = sub-genre median | Minutes a visit vs the typical game of its type that day | The **retention proxy** you can get for any competitor |
| **Visits** per day | Plays, new and returning | Visits ÷ daily players ≈ sessions per player (habit) |
| **Escape benchmarks** (or the game's own type) | Percentile for average players, like %, minutes a visit, against all games of that type with 30+ players | A game in the top 30% on minutes but bottom 30% on likes has a good loop and a frustrating moment |
| **Competition** | Nearest games of the same type by size | Ready-made competitor list |
| **Store** | Game passes, highest price first | Copy price points from rivals that earn |
| **Badges** | Badges earned most in the past day | A free funnel; see README "Badges" |
| **When people play** | Hourly curve over a typical day, with region ("Evening in Europe") | Best hour for updates and events; which language to translate first |
| **After its update on …** | 3 days after an update vs 3 days before | Did the update work? Do this for rivals as well as yourself |
| **Icon and thumbnails** | Every icon it has shown | See which icon tests a rival ran; pass on to whoever owns art |

Reading it with curl: the page embeds its data as JSON. `grep -o '"note":"[^"]*"'` lists the
blocks, and each block has a `"v":[…]` series. Use the browser pane's `get_page_text` for the
readable numbers.

## Lists (left menu), the market side

| Page | Use |
|---|---|
| `/rising` | Biggest weekly gainers: what's catching on right now |
| `/list/new` | Games released this week, by players, with their game type. **The best "is this type working for new games" check** |
| `/list/highs` | Games at an all-time high today |
| `/list/type` | **Game types** (tag-based: Escape, Horror, Tycoon, Steal a…, Obby…) with total players and weekly change. Use for niche size |
| `/list/theme` | Themes (setting: food, animals, backrooms…) with players and change |
| `/list/feature` | Features (mechanics) that games share |
| `/list/search` | **Most searched** terms and how many players their results hold, with weekly change. Demand signal for a name/keyword |
| `/list/words` | Words taking off in game names |
| `/list/updates` | Biggest updates: which updates moved players |
| `/list/ads` | Top advertisers: who is buying traffic (an ad-propped game can collapse when ads stop) |
| `/list/money` | Paid extras: monetization patterns |
| `/list/look` | Icon styles that are working |
| `/list/language` | Games by language |
| `/list/tape` | Changes of hands: games that were sold or moved |
| `/list/calendar`, `/list/event/live` | Roblox events and calendar |
| `/studios`, `/list/earners` | Studios and top earners |
| `/charts` | Roblox chart positions |

Each list has **Rising / Falling** tabs. Rising tells you what to ride; Falling tells you what to avoid.

## Gotchas

- Name and creator can show the name stored on Roblox, which may differ from the display title.
  Match by universe id, not name.
- "Daily players" and "Session length" are estimates ("It may not be exact"). Use them for
  ranking and direction, not for exact payouts.
- Benchmarks cover only games of the same type with 30+ players that day. A tiny game gets no percentile.
