---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/MARKET-2026-11-03.md"
---
> Снимок `r-projects/Cheese-Horror/MARKET-2026-11-03.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# Cheese [Horror]: market and competitor analysis, 2026-11-03

> Read on **2026-11-03, ~18:00–19:30 UTC** from public trackers (RoTerminal, RoWatcher, CCUCheck),
> the Roblox badges API and RoLearn reports. Method: `roblox-game-growth/market-research/` in
> rstudio-skills. Tracker numbers are estimates (±30% on daily players, checked against our
> Creator Hub data). Revenue is shown in R$/month as the trackers estimate it.

## 1. The niche: "Cheese Escape" games

| Game | Live CCU | 30-day daily avg | Daily players (est.) | Session | Likes (Escape pct) | Released / last update | Robux est. / month | Algorithm |
|---|---|---|---|---|---|---|---|---|
| **Cheese Escape [Horror]** (Spirow734) | 2,023–2,231 | ~2,000, flat | **173,844** | 9.6 min | 86.7% (70th) | 2020 / **2025-08-31** (14 months idle) | ~938K R$ | algoReach 322; Roblox search top 10 for "horror" (#9), "scary" (#4), "juegos de terror" (#5); Fun with Friends charts in Brazil, Kazakhstan, LatAm |
| **[🧀]Cheese Escape: The Maze** | 1,445–1,452 | ~1,900, flat | **153,690** | 8.6 min | 79.2% (44th) | 2026-06-29 / **2026-09-13** (7 weeks idle) | ~1.37M R$ | algoReach 295, breakout 58; Fun with Friends in Brazil, Kazakhstan, Algeria; #7 Russian-language game |
| **Cheese Escape : Dark Maze** | 318–324 | ~230, flat | 29,067 | 7.3 min | 80.4% (48th) | 2026-01-18 / 2026-11-01 (active) | ~264K R$ | none. Returning visits 93% (98th pct) |
| **🎃Cheese [Horror] 🧀 (ours)** | 145–170 | 66 → **91 (7 d)** | 11,079 | 8.8 min | **70.9% (23rd)** | 2026-09-30 / 2026-10-31 | low confidence | **none** |
| Climb Scary Cheese Escape Tower | 55 | | | | 75.2% | Tower obby | | |
| Cheese Escape: Rats Edition | 35 | | | | 62.1% | | | |

- The niche holds **~4,100 CCU**. The leader has 51%, The Maze 35%, Dark Maze 8%, **we have 3.5%** (#4).
- Escape "typical" (median of 806 Escape games with 30+ players): 51 avg players, 80.7% likes, 8.0 min a visit.
- Nearby cheese ideas outside Escape: *Steal a Cheese 🧀* (2.2K CCU, 95.6% likes, "Steal a…" wave), *Cheese Tower Defense* (383).

### What the comparison says

1. **Session is not our gap.** We have 8.8 min vs 7.3–9.6 for the rivals, above the Escape median.
2. **Likes are our worst number.** At 70.9% we are the lowest of the four and in the 23rd percentile. Every rival is at 79–87%.
3. **Discovery is the real gap.** The two big games get **150–175K daily players** from Roblox search
   ranks and Fun with Friends charts (algoReach ~300). We have **11K, nearly all new players**
   (Start badge 11,989/day ≈ our daily players), so our traffic is ads. The algorithm hasn't picked us up.
4. **Completion:** our "The End?.." badge goes to 494/day, which is **4.1%** of Start. Dark Maze's "Escaped" badge
   goes to **8.8–9.2%** of its join badge, with 18% playing 20+ min and 5% reaching chapter 2. Players finish
   their maze twice as often as ours. Our step-16 Green key → Escaped wall (66% quit, see README §2)
   explains most of the difference.
5. **The leader is an absent developer** (no update since 2025-08-31) and still holds 2K CCU.
   **The Maze** went from 0 to ~2K CCU in under 3 months (June → September) and is now 7 weeks without an update.
   Both are the masterclass "proven concept + idle owner" setup. The niche lets a newcomer in.

## 2. Store comparison (price in R$)

| Item | Ours | Dark Maze | The Maze | Leader |
|---|---|---|---|---|
| Become Rat | 199 | 249 | 249 | 299 ("Become a rat!") |
| Become Rat + See Rat | 220 | 259 | | |
| Rainbow Carpet | 299 | 499 | | |
| Rainbow Key + Slap Glove | 219 | 219 | | |
| Rainbow Key | 199 | | | |
| Cheap consumables / utilities | Hint (R$9) | ADMIN 200 | **X-ray Cheese 79, Speed Coil 79, Body Swap 99, Slap Glove 99** | Extra Life |

- Our main passes are **20–40% cheaper** than every rival's: Become Rat 199 vs 249–299, Carpet 299 vs 499.
- The Maze earns the most per player and has a **79–99 R$ tier**. We have nothing between R$9 and 199.

## 3. Trends and seasonality

- **Game types (RoTerminal, 7 days):** Horror 671K players, +11.4%. Escape 872K, +4.4%. The search term
  "horror" sits at 93.9K players in results, +19%. The type is healthy and growing, not a fading wave.
- **No Halloween cliff in this niche.** RoLearn's horror report claims horror runs at 3× in Sep–Oct and
  1.4× in Nov–Dec. But the three rivals were flat through October, and Monday Nov 2 was **+14%** vs Monday Oct 26.
  Don't expect a drop in November. If one comes, compare it with the rivals before calling it decay.
- **Weekly cycle:** for the rivals, Sat–Sun run **+40–85%** over Tue–Wed (leader: 2,632–2,856 on Oct 24–25 vs
  1,508–1,535 on Oct 20–21). Ours shows only ~+10%, because our traffic is mostly ads and we're still
  growing. As organic traffic grows, expect the same weekend swing. Ship updates on **Thursday/Friday**.
- **Peak hour:** 18:00–19:00 UTC ("evening in Europe") for us and the rivals.
- **Audience:** the rivals chart in **Brazil, Kazakhstan, Guatemala, Bolivia, Ecuador, Peru, Algeria**, and
  The Maze ranks as a **Russian-language** game. Portuguese, Spanish and Russian matter here.

## 4. Prediction (idea-validation §3)

| | |
|---|---|
| Class | **Growing**: +34% week over week, the only cheese game growing (rivals −10% to +5%) |
| Breakout score | 32 (2 of 4 signals; no algorithm appearances) → base rate **~4%** to break out on its own |
| Ceiling now | 11,989 new/day × (8.8 min × 1.3) ÷ 1440 ≈ **95 CCU** (7-day avg is 91; weekend peaks ~200). Bound by ad spend |
| If likes reach ~80% and completion ~9% (Dark Maze level) | ~**250–350 CCU** (Dark Maze territory: ~29K daily players with no algorithm) |
| If the algorithm / search picks us up (The Maze path) | **1–2K CCU** within ~2–3 months. Needs likes ≥ 80% plus regular updates; The Maze did it from June to September |

## 5. What to do with this

These fit into TODO-growth.md. Owners are tagged the same way.

1. **[Claude/You] Likes first.** Everything that gates the algorithm points at our 70.9% likes.
   - Ship the already-built fixes: Hint, funnel logging, earlier playtime rewards.
   - Ease the Green key → Escape wall.
   - Add a "Like the game" prompt after the escape (only after a win, so only players who finished see it).
   - Target: 80% in 2 weeks.
2. **[Claude] Completion 4% → 9%.** Shorten or signpost the end chain; the Hint already points the way.
   Add a mid-run badge (e.g. "Red key found") so we can read our own badge funnel the way we read rivals'.
3. **[You] Prices.**
   - Raise Become Rat to 249 and Rainbow Carpet to 399–499, matching rivals.
   - Add a 79–99 R$ tier (e.g. X-ray Cheese for 30 s, Speed Coil, Extra Life).
4. **[Co-owner] Search and title (pass on).** The leader ranks for "horror", "scary", "juegos de terror". Pass on:
   - Name and description should carry those words.
   - Add Portuguese / Spanish / Russian translations.
5. **[Both] Cadence.** Both big rivals are idle. A visible update every 1–2 weeks (Thursday/Friday) is the
   cheapest edge we have. RoLearn: top horror games ship every 4–6 weeks.
6. **Re-check on ~2026-11-10:**
   - our likes %;
   - The End ÷ Start;
   - breakout score / algoReach;
   - daily players vs The Maze.

Unverified: the leader's badge funnel (its badge names don't match the order they're awarded), and the
"Robux / month" estimates (RoTerminal marks them "rough estimate").
