---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/market-research/trends.md"
---
> Снимок `rstudio-skills/roblox-game-growth/market-research/trends.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Trend analysis: which page answers which question

Use this when the task is "what's trending", "is this trend still worth it", or "when should we
launch/update". Date every finding. Trends on Roblox turn over in weeks.

| Question | Open (in this order) |
|---|---|
| What is rising **this week**? | RoTerminal `/rising` and `/list/highs` → CCUCheck `/movers` → RoWatcher `/breakout-lab` |
| Which **themes / mechanics** are growing? | RoWatcher `/trends` (Rising, Emerging, Cooling; share of platform CCU; breakouts) → RoTerminal `/list/theme`, `/list/type`, `/list/feature` with the Rising tab |
| Which **words in names** are catching on (early wave signal)? | CCUCheck `/name-trends` (new games using the word, players, 12-week sparkline) → RoTerminal `/list/words` |
| What do players **search** for? | RoTerminal `/list/search` (term, players in results, weekly change) → RoLearn search-trends report for context |
| Are **new games** of this type breaking in? | RoTerminal `/list/new` → RoWatcher `/emerging` → CCUCheck `/track-record` (games found under 200 that passed 5k, days to peak) |
| Which **genres** are growing / pay best? | RoWatcher `/genres` (opportunity score, revenue per 1K CCU, 7/30/90 d) → RoLearn `/discover/genres/` and quarterly reports |
| Is the **algorithm** pushing a game? | CCUCheck `/charts` or RoMonitor `/charts/` (Up-and-Coming, Trending in <genre>) → RoWatcher `algoReach`, `/algorithm` (sign-in) |
| Is a rival's growth **bought**? | RoTerminal `/list/ads` → RoWatcher `isSponsored` |
| Did a rival's **update** work? | RoTerminal game page "After its update" block → RoMonitor "Last Release" + CCU chart → RoWatcher `/games/:id/changes` (renames, new thumbnails) |
| **When** to launch / run an event? | RoLearn seasonal and genre reports (seasonality index) → RoTerminal "When people play" (peak hours, region) |
| Long-term **direction** of a genre? | RoLearn quarterly / annual reports → RoWatcher genre 90-day trend |

## Reading a trend

1. **Stage.** Count new games per week for the theme or word (CCUCheck name trends, RoTerminal new).
   - Few new games and rising players per game: **early**, enter fast.
   - Many new games and falling players per game: **saturated**, enter only with a twist.
   - Players falling for 3+ weeks: **over**.
2. **Who holds it.** If one game holds most of the trend's players, the trend is that game. Copying
   it means competing with it head-on.
3. **Time left.** Wave games peak 14–72 days after they appear (most around 20–35). If shipping
   takes longer than about half of that, pick an evergreen type and borrow only the trend's
   theme or mechanic.
4. **Fit.** Check it against the masterclass 20% rule and the idea scorecard
   (idea-validation.md §2) before committing.

## Output

```
Trend: <name> (<theme/mechanic/word>), checked <date UTC>
Size: <players> (<x>% of platform), <+/-%> 7 d / 30 d; <n> games, <k> breakouts
Stage: <early / saturated / over>; leader holds <y>%
New games this week with 300+ CCU: <list>
Verdict: <ride / borrow the theme for an evergreen game / skip>, because <numbers>
```
