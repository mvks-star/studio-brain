---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-game-growth/market-research/idea-validation.md"
---
> Снимок `rstudio-skills/roblox-game-growth/market-research/idea-validation.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Idea validation and launch prediction

Two jobs:
- **§2** Score a game **idea** before anyone builds it.
- **§3** Predict whether a **fresh game** (days 1–30) will take off.

Every threshold here is a rule of thumb from public trackers, not Roblox data. Say so in the
report and give ranges, not single numbers. Site guides: [[roblox-game-growth — market-research - roterminal|roterminal.md]],
[[roblox-game-growth — market-research - rowatcher|rowatcher.md]], [[roblox-game-growth — market-research - ccucheck|ccucheck.md]].

## 1. Pin the idea down first

Write it as one line: **type + theme + hook + session shape**. For example: "Escape (type) in a
cheese maze (theme), a rat hunts you and players can become the rat (hook), 10–15 min runs (shape)".
Then list the 3–5 closest existing games: CCUCheck `search`, the RoTerminal game type list,
and RoWatcher "Similar games". If you can't find any, the idea is either new (rare) or its keywords
are wrong. Search again with the words a kid would type (RoTerminal `/list/search`).

## 2. Idea scorecard (0–3 each, 21 max)

| # | Criterion | Where | 0 | 3 |
|---|---|---|---|---|
| 1 | **Demand**: players in this type + theme | RoTerminal `/list/type`, `/list/theme`; sum of the closest games' CCU | < 5k total | > 100k total |
| 2 | **Momentum**: is it rising? | RoTerminal Rising tab, RoWatcher `/trends`, CCUCheck `/name-trends` | Falling for 3+ weeks | Rising week over week, and not yet flooded (see §2a) |
| 3 | **New games break in** | RoTerminal `/list/new`, RoWatcher `/emerging`; count this week's new games of the type with 300+ CCU | none | 3+ |
| 4 | **Openness**: room below the leader | Top 10 of the type: share of the #1 game; number of games at 200–5k CCU | #1 holds > 70%, no mid-size games | Many mid-size games, none dominant |
| 5 | **Engagement of the type** | RoTerminal benchmarks: median minutes a visit, median like % | < 5 min | > 12 min |
| 6 | **Money** | RoWatcher revenue per 1K CCU of the genre; rivals' store prices (RoTerminal) | < $7K / 1K CCU, rivals sell nothing | > $13K / 1K CCU, rivals sell passes at 199–999 R$ |
| 7 | **Our edge**: a 20% twist on the leader + can we ship it in time | masterclass §20% rule; rivals' dislikes and comments; build size | Pure clone, or 2+ months to ship into a 2-week wave | Clear fix of the leader's pain, shippable before the wave peaks |

Reading the total: **15+** build it. **10–14** build only with a sharp twist, or re-scope.
**< 10** pick another idea, or a remake candidate (RoWatcher `/remake-candidates`).

### 2a. Wave or evergreen?

- **Waves** (meme names: "Steal a …", "Don't …", "+1 … every second", "Ragdoll …") rise and peak
  in **2–6 weeks**. CCUCheck's found-early games peaked **14–72 days** after being found, most
  in 20–35. If you need more than ~2 weeks to ship, you arrive after the peak. Ride a wave only
  with a game you can build in days.
- **Saturation check**: on CCUCheck name trends, the number of new games using the word rises
  while players per new game falls. That means the wave is full.
- **Evergreen** types (Escape, Horror, Tycoon, Obby, Tower defense) change slowly. Win on
  quality and retention, not timing.

### 2a'. Seasonality

Some genres swing hard with the calendar. RoLearn's horror report gives a horror CCU index of
Sep–Oct **3.0×**, Nov–Dec 1.4×, Jan–Feb 0.7× (editorial; check against RoTerminal history of
last year's horror leaders if you can). Launch into the rising side of the season. When a game's
CCU drops after a seasonal peak, compare it with its rivals' drop before you call it decay.

### 2b. Market-level traps

- Don't size a niche by Roblox's genre field: RoWatcher "Horror" showed ~2k CCU while RoTerminal's
  *Horror* game type showed ~670k (2026-11-03).
- A leader buying ads (RoTerminal `/list/ads`, RoWatcher `isSponsored`) inflates the type's CCU.
- A revenue estimate with "low confidence" is a tier, not a number.

## 3. Will a fresh game take off? (days 1–30)

### 3a. Pull these (5 minutes)

| Signal | Source | Healthy (rule of thumb) |
|---|---|---|
| 7-day avg CCU and its change vs the previous 7 days | CCUCheck `/games/<placeId>.md` or `/history`; RoTerminal "Growth" | Growth > +30% / week while young |
| Session length vs its type's median | RoTerminal session chart + benchmarks | ≥ median; ≥ 1.5× is strong |
| Like % and its percentile in the type | RoTerminal benchmarks | ≥ 80%, or above the type's 50th percentile |
| New players per day and completion | Badges API: start badge `pastDayAwardedCount`; end badge ÷ start badge | New players/day rising; completion ≥ 10% for a run-based game |
| Algorithm test | CCUCheck `/charts` (Up-and-Coming, Trending in genre); RoWatcher `algoReach`, `breakoutSignals.algorithmAppearances` | Appears on any Roblox chart |
| Bought traffic | RoWatcher `isSponsored`; RoTerminal `/list/ads` | Growth that isn't only ads |
| Breakout score | RoWatcher `breakoutScore` | See base rates |

**Base rates** (RoWatcher breakout lab, 30 days, as of 2026-11-03): score 60–79 → 28% reached
a milestone; 40–59 → 10%; 20–39 → 4%. Most games never break out; start from these odds and
move them with the signals above.

### 3b. Classify

| Class | Pattern | Usual outcome |
|---|---|---|
| **Breakout candidate** | Growth ≥ 2× / week, session ≥ median, on an algorithm chart | Peaks in 2–5 weeks. Ship content and monetization **now**, while the traffic is there |
| **Growing** | +10% to +100% / week, mixed engagement | Grows while the source lasts (ads, search). Find which metric is below median and fix it |
| **Plateau** | ±10% / week | CCU stays near the ceiling below; it moves only if retention moves |
| **Decaying** | < −10% / week for 2 weeks, no update, and rivals of the same type are *not* falling as much | An update must change the first 5 minutes, not add late content |

A drop shared by the whole type (e.g. horror in November after Halloween) is seasonality, not
decay. Compare the game's week-over-week change with 3–5 rivals' before classifying.

### 3c. Ceiling estimate

With no Creator Hub access:

`plateau CCU ≈ new players per day × lifetime minutes per new player ÷ 1440`

- New players per day ≈ the start badge `pastDayAwardedCount` (only if the badge is given on join).
- Lifetime minutes ≈ session length × **1.3** when D1 is weak (< 10%), × **2–3** when D1 is
  20%+. Players who come back add minutes. Without D1 data, use 1.3 if likes are below the
  type's median, 2 otherwise.

With Creator Hub data, use `CCU ≈ DAU × minutes per DAU ÷ 1440` (`../reference/analytics-playbook.md`).

### 3d. Report format

```
Game: <name> (<universeId>), checked <date UTC>
Now: <CCU>, 7-day avg <x> (<+/-%> vs prev 7), peak <y> on <date>
Engagement: session <m> min (type median <m0>), likes <l>% (<pct>th pct), completion <c>%
Traffic: <new>/day new players; algorithm charts: <yes/no>; ads: <yes/no>
Class: <Breakout / Growing / Plateau / Decaying>; breakout score <s> → base rate <r>%
Ceiling now: ~<a>–<b> CCU. If <metric> reaches <target>: ~<c>–<d> CCU
Biggest lever: <one metric + the fix>; 3 closest rivals: <name CCU session likes>
```

## 4. Worked example: Cheese [Horror], 2026-11-03

- **Now:** 140–170 CCU, 7-day avg 91, 30-day avg 66, up 465% in 30 days, peak 183 on Nov 1 (CCUCheck).
- **RoTerminal:** growth +34%, players +56% vs last week, ~11.1k daily players (+26%),
  session 8.8 min (+12% vs typical). Escape percentiles: avg players **64th**, likes **23rd**,
  minutes **60th**.
- **Badges:** Start 11,932/day, The End 490/day → **4.1% completion**.
- **RoWatcher:** breakout 30 (2 of 4 signals, no algorithm appearances) → **~4%** base rate.
  Revenue estimate "low confidence".
- **Rivals (CCUCheck search "cheese escape"):** Cheese Escape [Horror] 2,231 CCU (86.7% likes),
  [🧀]Cheese Escape: The Maze 1,694 (79.3%), Cheese Escape: Dark Maze 304.
- **Ceiling:** 11,932 × (8.8 × 1.3) ÷ 1440 ≈ **95 CCU**, which matches the 7-day avg of 91.
- **Verdict:** *Growing* on ads and search, not a breakout. Likes (23rd percentile) and
  completion (4%) cap it. Reaching 20% D1 roughly doubles lifetime minutes, giving
  ~150–250 CCU on the same traffic. The lever is retention, not more traffic. This is the
  same conclusion the Creator Hub data gave (case-study-cheese.md), from public data only.
