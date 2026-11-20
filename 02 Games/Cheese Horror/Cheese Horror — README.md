---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/README.md"
---
> Снимок `r-projects/Cheese-Horror/README.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# 🎃Cheese [Horror] 🧀

> **Snapshot date: 2026-11-02.** Analytics cover 2026-10-11 → 2026-11-01 (UTC). Live stats were read on 2026-11-02.
> The code and config were read from Studio on 2026-11-02. After that date, check everything again before trusting it.

| | |
|---|---|
| Owner | Group **Big Bear Gamez** (893261132) |
| Place / Universe | 135288861776181 / 10768698521 |
| Created | 2026-09-30, first real traffic on 2026-10-11 |
| Genre | Survival → Escape ("Cheese Escape" style horror maze) |
| Server size | 20 players |
| Growth plan | [[Cheese Horror — TODO-growth|TODO-growth.md]] · [[Cheese Horror — PUBLISH-LOG|PUBLISH-LOG.md]] (update chain) · [[Cheese Horror — MODES-PLAN|MODES-PLAN.md]] |
| Market & competitors | [[Cheese Horror — MARKET-2026-11-03|MARKET-2026-11-03.md]] |
| Raw data | [analytics/2026-11-02/](analytics/2026-11-02/) · [analytics/2026-11-05/](analytics/2026-11-05/) · [analytics/2026-11-06/](analytics/2026-11-06/) (Open Cloud) |
| Latest snapshot | **2026-11-06** (section 2c) |

---

## 1. The game

**Fantasy:** you're trapped in a dark cheese maze and a giant rat is hunting you.
**Goal:** collect 10 cheeses, open the doors and escape.
**Unique mechanic (the "20%"):** you solve puzzles instead of just grabbing keys. There are valves, levers, presses, a wire puzzle, an elevator, and tools like the crowbar, plank and hammer.
**Tension:** one AI rat, or a player who is the rat.

### Mechanics in the build (from Studio, 2026-11-02)

| System | Where | Notes |
|---|---|---|
| Maze run: cheese, keys, doors, objectives | `CheeseService`, `CheeseSpawner`, `ObjectiveHandler`, `DoorHandler`, `LobbyDoorHandler` | HUD shows a "🧀 0/10" counter and the current objective ("Find the Grey Key") |
| Puzzles | `ValveHandler`, `LeverHandler`, `PressHandler`, `PuzzleHandler`, `ElevatorHandler`, tools `Crowbar/Hammer/Plank` | This is the unique mechanic |
| AI rat | `RatService` + `RatAI` + `RatFactory` | 1 AI rat per server. Scale 1.016, speed 17, 400 HP. It is removed while a player is the rat |
| Play as the rat | `RatService`, `RatFrameClient` | Pass **Become Rat**, or **Rat Tickets**: 1 ticket = 2 min (`EconomyConfig.RatTicket.Duration = 120`). Only 1 ticket rat at a time, with a queue of up to 20. The rat earns 25 coins per catch |
| Rat skins | `ReplicatedStorage.RatSkins`, `ItemsConfig.RatSkins` | 11 skins costing 400–9,000 Cheese Coins. Angel Rat is code-only. Each skin has a `FacingYaw` attribute that fixes its direction |
| Flashlight + batteries | `Assets.Tools.Flashlight`, `TutorialService`, `InventoryService` | Given by the tutorial, then auto-equipped from the inventory |
| Tutorial | `TutorialService`, `TutorialHandler` | Has funnel steps (`LogFunnelStepEvent`) |
| Cutscene system | `Modules.Cutscene` (Director, ScreenFX, `Scenes.TestRat`) | Only a test scene exists so far |
| Currencies | Cheese Coins, Rat Tickets, Revives, Candy (event) | `EconomyConfig` |
| Daily rewards (7 days) | `DailyRewardsService`, `RewardsConfig.Daily` | D2 = 1 ticket, D5 = 2 tickets, D7 = 3 tickets |
| Playtime rewards (per session) | `PlaytimeRewardsService` | 1 min Bloxy Cola → 5 min 25 coins → 15 min Slap Glove → 20 min 100 coins → 35 min 1 ticket |
| Collectables on the map | `CollectablesService` | 12 coins, 45 candy, 1 ticket per spawn |
| Inventory + shop | `InventoryService`, `InventoryClient`, `CurrencyShopService`, `ShopModule` | Coins buy rat skins |
| Codes | `CodesService/CodesConfig` | CHEESE, RATTIME, SPOOKY (expires 2026-11-05), ANGELRAT |
| Offers | `OfferService`, `OffersConfig` | "Stay gift" (temporary Fusion Coil when the player opens Esc) and "Jail the rat" on every 3rd death |
| Troll products | `TrollService` | Kill, fling, ice, slow, blind, scream, jail the rat |
| Revive | `TrollService.ReviveModule`, `ReviveClient` | Consumable, R$5 |
| Halloween event | `HalloweenService`, `HalloweenShopClient`, event tools (Candy Bag, Magnet, Pumpkin Radar, Ghost Potion, Witch Broom) | **Halloween is over.** The title still has 🎃 |
| Leaderboards | `LeaderboardManager` | Speedrun time and playtime (physical boards) |
| Social | `GroupVipService`, `MeetTheOwnerService`, `ChatTagHandler`, `EventRsvpHandler` | |
| Analytics | `Modules.Analytics` | Funnels plus economy events (Gameplay / Timed Reward / IAP / Shop) |

A play-test on 2026-11-02 started cleanly: no `Init` errors, the AI rat spawned, and the funnel event fired.

### Monetization catalogue (prices from `GetProductInfo`, 2026-11-02)

Prices change over time. October sales show the same pass at several prices (Become Rat sold at 199, 115 and 79).

**Game passes:** Become Rat 160 · Rainbow Key 160 · Rainbow Carpet 240 · X-Ray 32 · Speed Coil 24 · Slap Glove 24 · See Rat 8. There are also bundles: Become Rat + See Rat, and Rainbow Key + Slap Glove.

**Dev products:** Revive 5 · Jail rat 12 · Slowness 16 · Ice 24 · Blindness 28 · Fling 32 · Kill 40 · Donation 2.
**Coin packs** (500 / 1,200 / 3,000 / 7,000 / 16,000) cost 40 / 80 / 184 / 384 / 800.
**Ticket packs** (1 / 3 / 5 / 10) cost 16 / 40 / 60 / 104. Both kinds of pack were **added around 2026-10-31**, so they are missing from the October sales.

---

## 2. Analytics snapshot — 2026-11-02

Benchmarks are rules of thumb, not official Roblox numbers.

### Live (public API, 2026-11-02)

| Playing | Visits | Favorites | Likes | Max players |
|---|---|---|---|---|
| **101** | 273,010 | 592 | 60 👍 / 25 👎 = **71%** (weak, healthy is 85%+) | 20 |

CCU check: 16,450 DAU × 9.58 min ÷ 1440 ≈ **109**, which matches the 101 live players. ✔

### Engagement

| Metric | Value | Rule of thumb |
|---|---|---|
| DAU | 1.5k (Oct 11) → 9.5–13k (Oct 17–28) → **16.45k (Nov 1)** | Above the "Top 7,500" benchmark (9.9k on Oct 31) |
| MAU (Nov 1) | 187.8k | |
| Avg session | 6.8 → **7.9 min** (rising) | |
| Minutes per DAU | 7.7 → **9.6 min** (rising) | 15–20+ is needed for real CCU |
| D1 retention | **6–7.5%** (best 9.0% on Oct 16) | weak below 10%, healthy 15–25% |
| D7 retention | **0.3–1.0%** | weak below 2%, healthy 5%+ |
| Stickiness DAU/MAU | 63% → **8.8%** (falling as ads bring one-time players) | weak below 15% |
| Sessions/day | ~20k (Nov 1) | ~1.2 sessions per DAU |

**New users still playing in their first session:**
1 min **88.7%** · 2 min **74.2%** · 5 min **48.0%** · 10 min **25.9%** · 15 min 14.6% · 20 min 8.4% · 30 min 2.8%.
The curve decays smoothly with no cliff, so no single bug is causing it: the hook is weak. Half of new players are gone by about 4.7 minutes, and the healthy target at 5 minutes is 70%.

### Discovery (Oct 11 – Nov 1)

| Source | Impressions | Plays | Share of plays | CTR | D7 | 7-day playtime/user |
|---|---|---|---|---|---|---|
| Sponsored Ads | 1,493,022 | 127,017 | **69%** | 8.5% | 0.53% | 9.4 min |
| Teleport (own rejoin) | — | 18,442 | 10% | — | 1.76% | 11.8 min |
| Home Recommendation | 239,040 | 13,634 | 7.4% | 5.7% | **3.42%** | **15.8 min** |
| Friends | 18,113 | 10,984 | 6.0% | 60.8% | 0.59% | 13.2 min |
| Search | 499,539 | 7,621 | 4.2% | **1.5%** (weak below 2%) | 1.23% | 12.7 min |
| Search Ads | 35,088 | — | — | — | — | — |

- **69% of players come from paid ads**, and they retain worst (0.53% D7).
- Home recommendation players are the best users: D7 is 6× higher than from ads. The algorithm is testing the game now, and retention is what decides whether it keeps recommending it.
- Search gets 500k impressions but only a 1.5% CTR. The title and icon don't win the "cheese escape" search. *(Co-owner handles title, icon and ads.)*
- The "not interested" rate is falling: 290 → 88 per million impressions (Oct 22 → Nov 1).

### Audience (MAU, 2026-10-31)

- **Countries:** Indonesia 20.4k · Mexico 19.8k · USA 15.8k · Brazil 9.5k · Saudi Arabia 8.9k · Kazakhstan 7.2k · Argentina 6.8k · Russia 5.8k · Philippines 5.6k · Thailand 4.4k
- **Languages:** Spanish **30%** · English 29% · Indonesian 12% · Russian 12% · Portuguese 6% · Arabic 5% · Thai 2%. About **70% of players don't speak English**.
- **Gender:** male 54% · female 36% · unknown 10%.
- **Plus (Premium) subscribers in game:** 13 → 34–50 per day. Their playtime earns engagement payouts.

### Money

| Metric | Value | Benchmark |
|---|---|---|
| Robux spent, Oct 11 – Nov 1 | **11,846 R$** | |
| Last 7 days (Oct 26 – Nov 1) | **7,338 R$ ≈ 1,050 R$/day** (best day 1,720 on Oct 31) | "Top 10,000" = 2,811 R$/day |
| Paying users/day | 14–20 (last 7 days) | "Top 10,000" = 21 |
| Payer conversion | **0.08–0.13%** of DAU | weak below 0.1% |
| ARPDAU | **0.03–0.12 R$** | |
| ARPPU | 35–95 R$ | |
| Split | Passes **91.5%** · dev products 8.5% | consumables should carry far more |

**October sales file** (281 purchases, 164 buyers, 51 repeat buyers, 15,410 R$ at list price):

| Product | Purchases | R$ | Share |
|---|---|---|---|
| Rainbow Key (incl. bundle) | 36 | 6,788 | 44% |
| Become Rat (incl. bundle) | 31 | 5,243 | 34% |
| Speed Coil | 27 | 736 | 5% |
| Rainbow Carpet | 2 | 598 | 4% |
| REVIVE (R$2–5) | **115** | 537 | 3.5% |
| X-Ray | 10 | 376 | 2% |
| Troll products (jail/slow/fling/blind/ice/kill) | 33 | ~700 | 4.5% |
| See Rat | 21 | 194 | 1% |

- Revive is the most-bought item by count: players **do** pay at the moment they die. It is just very cheap.
- The top buyer spent 766 R$. There is no whale product yet: the most expensive item is 240–299 R$.
- Revenue peaks are at **16:00 UTC** (the biggest), 22:00, 08:00 and 19:00.

### Economy (Cheese Coins, 2026-11-02 snapshot)

| Coins in | Coins out |
|---|---|
| Gameplay **358,240** · timed rewards 87,525 · IAP 7,000 | Shop **−9,750** (only 2% of what comes in) |

Coins pile up because the only thing to spend them on is rat skins. That makes coin packs worth little and inflates the economy.

### Competitors (search "cheese escape", 2026-11-02)

| Game | Playing | Visits | Max | Likes | Created / updated |
|---|---|---|---|---|---|
| Cheese Escape [Horror] (original) | 2,420 | 1.49B | 9 | 87% | 2020 / 2025-08 |
| [🧀]Cheese Escape: The Maze | 1,646 | 16.5M | 12 | 79% | 2026-06 / 2026-09 |
| Cheese Escape : Dark Maze | 299 | 31.8M | 20 | 80% | 2026-01 / 2026-11 |
| **🎃Cheese [Horror] 🧀 (us)** | **101** | 0.27M | 20 | 71% | 2026-09 / 2026-11 |
| Cheese Escape: Rats Edition | 51 | 1.5M | 25 | 63% | 2024 / 2026-11 |

The niche supports thousands of players. A clone that is only 4 months old (The Maze) sits at about 1.6k CCU with 12-player servers.

### Funnels (Creator Hub screenshots, 2026-11-02; raw in `analytics/2026-11-02/screenshots/`)

**Main run funnel:** 4,490 players spawned.

| Step | Players | Lost at this step | Of all spawned |
|---|---|---|---|
| 1 Spawned | 4,490 | — | 100% |
| 2 Tutorial done | 3,753 | 16.4% | 83.6% |
| 3 Cheese 1 | 3,753 | 0% | 83.6% |
| 4 Cheese 5 | 2,983 | **20.5%** | 66.4% |
| 5 Cheese 10 | 2,931 | 1.7% | 65.3% |
| 6 GreyKey | 2,930 | 0% | 65.3% |
| **7 RedKey** | 1,310 | **55.3% ← the biggest wall (1,620 players)** | 29.2% |
| 8 *(no label)* | 1,079 | 17.6% | 24.0% |
| 9 YellowKey | 1,079 | 0% | 24.0% |
| 10 Plank | 783 | 27.4% | 17.4% |
| 11 WhiteKey | 743 | 5.1% | 16.6% |
| 12 BrownKey | 554 | 25.4% | 12.3% |
| 13 Hammer | 498 | 10.1% | 11.1% |
| 14 BlueKey | 497 | 0.2% | 11.1% |
| 15 GreenKey | 366 | 26.4% | 8.2% |
| **16 *(no label)*** | 123 | **66.4% ← the final wall** | 2.7% |
| 17 Escaped | 123 | 0% | **2.7%** |

- **Key-use funnel** (counts players who used each key): GreyKey 2,903 → Red **44.5%** → Yellow 82% → White 68% → Brown 75% → Blue 91% → Green 73%. Only 12.4% of players who use the Grey key reach the Green key.
- **Tutorial funnel:** grab GreyKey 3,628 → collect cheese **69%** → open GreyDoor 93% → completed 94%, so 60% overall.
- **Playtime rewards** (per session): 1 min Bloxy Cola 808 → 5 min coins 72% → **15 min Slap Glove 33%** → 20 min coins 20% → **35 min ticket 4%**. The timers sit past where most players have already left.
- Steps 8 and 16 have **no names**. Found on 2026-11-03: they were *never logged* (8 = Crowbar, 16 = Wires). The step-16 drop is really **Green key → Escaped**, and the step-8 drop is **Red key → Yellow key**. Fixed the same day; see [[Cheese Horror — MAP-LOGIC|MAP-LOGIC.md]].

### Cohort retention (2026-11-02)

| Cohort | D1 | D2 | D3 | D5 | D7 |
|---|---|---|---|---|---|
| Oct 22–31 (typical) | 6.0–7.5% | 2.3–3.4% | 1.3–1.9% | 0.7–1.3% | 0.7–1.0% |

### Survival-genre benchmarks (Creator Hub, 7-day average, 2026-11-02)

| Metric | Us | Percentile | Median | Top 10% |
|---|---|---|---|---|
| Avg playtime | 9.4 min | **37th** | 11.4 | 27.9 |
| D1 | 6.78% | 43rd | 7.43% | 12.72% |
| D7 | 0.78% | 42nd | 0.97% | 2.79% |
| Payer conversion | 0.11% | **31st** | 0.23% | 1.14% |
| ARPPU | 69.4 | 56th | 54.6 | 206.9 |
| Play-through rate | 3.34% | **77th** ✅ | 1.87% | 4.37% |

Players click the game well (77th percentile), but they don't stay (37th–43rd) and they don't pay (31st).
Performance: **7.72% of CCU are on Android phones with under 2 GB RAM**, client FPS is 46, and session time by place is 5.8 min.

---

## 2e. Analytics snapshot — 2026-11-15 (Open Cloud API): result of updates 3+4

> Read on **2026-11-15 ~19:10 UTC**.
> Updates 3+4 went out as **place version 824 on 2026-11-11 17:13 UTC**: modes, glass capsules instead of the Red-key presses, cutscenes, prompts with line of sight, revive window 7 s.
> The owner republished **version 828 on 2026-11-14 09:45 UTC**.
> Clean days after update 3+4: **Nov 12–13**. Nov 14–15 aren't processed yet, except CCU and ads.
> Daily numbers: [analytics/2026-11-15/opencloud-daily.tsv](analytics/2026-11-15/opencloud-daily.tsv).

### What got better

| Metric | Before (Nov 7–10) | **After (Nov 12–13)** | Target |
|---|---|---|---|
| Minutes per DAU | 10.9–12.25 | **12.0 · 12.2** | 12 ✅ reached |
| Avg session | 8.7–9.8 | 9.35 · 9.5 min | flat |
| **D1** | 7.6–9.9% | **10.9%** (Nov 12 cohort, best ever) | ≥ 8% ✅ |
| **Tutorial completed** (of "Grab GreyKey") | 47.9% | **73.6%** | ⬆ +26 points |
| Tutorial "Press button → Grab RedKey" | 68% (lever) | **97.7%** (glass capsule) | the old biggest drop is gone |
| Chapter 1 GreyKey → RedKey | 54.6% | **68.1%** | ⬆ |
| Rewarded video ads | 151–343 R$/day | 219–246 (valid), Nov 14 ~317 projected | stable |
| Client crash rate | 0.53–0.63% | 0.52–0.69% | flat |

### What got worse, and why

**1. The final puzzle broke on version 824 (Nov 11 17:13 → Nov 14 09:45).**
Chapter 1, GreenKey → Wires (the picture puzzle in the final room):

| Window | GreenKey | Wires | Rate |
|---|---|---|---|
| Nov 10 – Nov 11 17:00 (before) | 3,215 | 1,584 | **49%** |
| **Nov 12–13 (v824)** | 2,747 | **244** | **8.9%** ❌ |
| Nov 14 10:00 → Nov 15 (v828) | 2,944 | 1,283 | **43.6%** ✅ almost back |

- Spawned → Escaped fell to **1.5%** on Nov 12–13 (6.5% before).
- Cause: `FinalRoomDecor.DustMotes`, an invisible 39×14×37 part over the whole room that carried the dust-mote particles.
  - It had CanQuery off, but it still caught the mouse clicks meant for the puzzle's ClickDetector tiles.
  - My Studio test only checked the vault and the sign. I never clicked the puzzle. **My mistake.**
- In version 828 the owner removed DustMotes and the EXIT sign, and the puzzle works again.
- **Rule:** never put an invisible volume over anything players click (ClickDetector) or a prompt. Particles go on small parts out of the way.

**2. Traffic: paid ads ended on Nov 8.**
- Sponsored Ads brought **7,752** players on Nov 7, then 32, then 0.
- DAU went from ~16k (Nov 7–10) to **10.6k / 12.4k** (Nov 12–13).
- Organic sources:
  - Home Recommendation 8.8k → **5.0k (Nov 12) → 8.2k (Nov 14)**: recovering;
  - Search 1.35k on Nov 14 (the best day).
- Peak CCU: 153 (Nov 12) → 214 (Nov 14) → **306 (Nov 15, Sunday, partial)**.

**3. Money per player dropped.**
- ARPDAU: 0.167 R$ (Nov 7–10) → **0.115 R$** (Nov 12–13), −31%.
- Revenue: 1,267 and 1,383 R$/day (before: 2.5–3.9k).
- Paying users: 43 and 57/day (before: 64–98).
- Part of this is the broken final room on those exact days (fewer escapes and fewer replays). Recheck once Nov 14–15 are processed.

| Product | Nov 9–10 (2 days) | **Nov 12–13 (2 days)** | Change |
|---|---|---|---|
| Rainbow Key | 1,213 | 556 | −54% |
| Become Rat | 973 | 278 | −71% |
| Hint | 805 | 334 | −58% |
| Rainbow Carpet | 627 | 209 | −67% |
| Speed Coil | 417 | 60 | −86% (banned in modes) |
| REVIVE | 333 | 161 | −52% (window is 7 s now) |
| Slap Glove | 183 | 253 | ⬆ |
| +10 Tickets | 91 | 249 | ⬆ |
| X-Ray | 189 | 216 | ⬆ |

- One +16,000 Cheese buy (700 R$) on Nov 9 also lifts the "before" side.

### Modes

- **The game sends no analytics for modes** (no funnel, no events), so we can't say yet how many play them or escape.
- That's the first thing to add (see TODO).

### D7 (cohorts Oct 28 – Nov 6)

1.15 · 0.95 · 0.99 · 1.28 · 1.24 · 1.21 · 1.14 · 1.16 · 0.87 · 1.22%. Still under the 1.5% target; the Nov 12+ cohorts land on Nov 19+.

---

## 2d. Analytics snapshot — 2026-11-10 (Open Cloud API): result of update 2

> Read on **2026-11-10 ~17:00 UTC**. Update 2 (wires assist, Red key in the tutorial, rewarded ads, Item Shop, ticket exchange) went live on **2026-11-06 20:32 UTC**, so **Nov 7–9** are the first clean days.
> Update 3 (modes) went live on 2026-11-10 at 16:45 UTC and isn't in these numbers yet.
> Daily numbers: [analytics/2026-11-10/opencloud-daily.tsv](analytics/2026-11-10/opencloud-daily.tsv).

| Metric | Before update 2 (Nov 4–5) | **After (Nov 7–9)** | Target |
|---|---|---|---|
| Minutes per DAU | 10.2–10.95 | **10.9 → 11.95 → 11.86** | 12 (almost there) |
| Avg session | 8.5–9.0 | **8.7 → 9.3 → 9.5 min** | ⬆ |
| D1 (cohorts Nov 5–8) | 6.9% (Nov 4) | **8.1% · 8.6% · 8.0% · 7.6%** | ≥ 8% ✅ on 3 of 4 days |
| D7 (Oct 28 – Nov 2 cohorts) | — | 0.9–1.3% | 1.5% (Nov 4 cohort lands Nov 12) |
| Revenue / day | 2,857 · 1,999 | **2,459 · 2,634 · 3,879 (record)** | ⬆ |
| Paying users / day | 38 · 49 | **78 · 64 · 98 (record)** | ⬆ ×2 |
| Payer conversion | 0.22–0.34% | **0.32 → 0.42 → 0.59%** | 0.25% target passed ×2 |
| Rewarded video ads | 0 | **151 · 245 · ~348 R$/day** (Nov 9 projected) | new income, ~10% of purchases |
| All ad formats, Nov 9 | ~27 | **~582 R$** (rewarded 348 + immersive video 225 + display 9, projected) | |
| DAU | 17.2k · 14.3k | 24.5k (record, Nov 7) · 15.2k · 16.7k | the Nov 7 spike was a traffic burst |
| Peak CCU | 210 · 217 | **328 (record, Nov 7)** · 177 · 255 | |
| Client crash rate | 0.45–0.61% | 0.53–0.63% | flat |

**Where players come from (Nov 3–9, unique):** **Home Recommendation 45.4k (37%)** · Sponsored Ads 29.7k (24%) · Continue 17.8k · Others 11.6k · Friends 9.9k · Search 5.1k · Cross-game 4.0k.
For the first time the **algorithm brings more players than paid ads** (on Nov 5: ads 42%, home 23%).
D1 of the Nov 7 cohort by source: Home rec **12.0%** · Cross-game 9.0% · Others 8.3% · Friends 7.8% · Search 6.9% · Ads 4.0%.

**New player first session (Nov 7–9, 43,398 sessions)** vs Nov 4–5:
1 min 90.2% (90.8) · 2 min **78.2%** (77.5) · 5 min **55.1%** (52.3) · 10 min **34.7%** (31.1) · 15 min **22.4%** (19.9) · 20 min **13.9%** (12.6) · 30 min **4.5%** (4.2).
Since Oct 29 the 5-min point went 48.6 → 55.1% and 10-min 27.7 → 34.7%.

**Run funnel (Chapter1, Nov 7–9)** vs Nov 4–5 (after update 1):

| Step → next | Nov 4–5 | **Nov 7–9** |
|---|---|---|
| Spawned → Tutorial done | 85.0% | 87.1% |
| Cheese 1 → Cheese 5 | 81.0% | **85.8%** |
| **GreyKey → RedKey** | 46.5% | **54.6%** ⬆ (the Red key in the tutorial helped) |
| YellowKey → Plank | 75.5% | 74.9% |
| WhiteKey → BrownKey | 78.7% | 76.8% |
| BlueKey → GreenKey | 70.6% | 69.8% |
| **GreenKey → Wires** | 44.0% | **53.2%** ⬆ (phone wire assist helped) |
| Wires → Escaped | 99.4% | 99.7% |
| **Spawned → Escaped** | 4.3% | **6.5%** ⬆ (Oct 29 – Nov 2 was 3.8%) |

**Tutorial (Nov 7–9):** grab GreyKey 45,301 → collect cheese 78.9% → open GreyDoor 74.0% → pull lever 71.4% → **grab RedKey 48.6%** → completed 47.9%.
**32% of players pull the lever but don't grab the Red key.** That's the biggest single drop in the game right now.

**Money by product (Nov 7–9):** Rainbow Key 2,224 · Become Rat 1,193 · **Hint 1,001 (#3)** · Rainbow Carpet 627 · Jail rat 545 · Speed Coil 507 · X-Ray 405 · REVIVE 342 · Become Rat + See Rat 308 · Rainbow Key + Slap Glove 306 · Slap Glove 286 · See Rat 237 · ticket packs 284 · +500 Cheese 70 · trolls 119.
Passes 5,580 vs dev products 2,399 (Nov 7–9) → dev products are **30%** now (8.5% on Nov 2).

**Economy (Nov 7–9):** coins in 8.93M (gameplay 7.30M, timed 1.63M) · coins out **720k (shop 714k)** = **8% of the source** (was 1.5%). The Item Shop and the exchange work, but coins still pile up.

## 2c. Analytics snapshot — 2026-11-06 (Open Cloud API, official Studio MCP)

> Read on **2026-11-06 ~16:55 UTC** through the official Roblox Studio MCP server (`open_cloud_invoke`, Analytics Query API).
> New since 2b: **Nov 5 is the first full day after the 2026-11-03 update**, the Nov 4 cohort's D1 is in, Nov 6 is partial (CCU/perf only).
> Daily numbers: [analytics/2026-11-06/opencloud-daily.tsv](analytics/2026-11-06/opencloud-daily.tsv).

| Metric | Nov 4 | **Nov 5** | vs 2b / target |
|---|---|---|---|
| DAU | 17,184 | **14,349** | ⬇ (ad traffic dipped; MAU 238.3k still rising) |
| Minutes per DAU | 10.22 | **10.95** | ⬆ 6th day in a row (was 9.2 on Oct 31) |
| Avg session | 8.46 | **9.00 min** | ⬆ |
| Peak CCU | 210 | **217 → 275 (Nov 6, partial)** | ⬆ record |
| **D1, Nov 4 cohort (first post-update)** | — | **6.9%** | ❌ target ≥ 8% (Nov 3 was 7.3%) |
| D1 by source, Nov 4 cohort | | Home rec **10.1%** · Others 8.9% · Cross-game 8.1% · Friends 5.8% · Search 5.4% · **Ads 4.4%** | ads still drag the average down |
| Revenue | 2,857 | **1,999 R$** | second-best day |
| Paying users | 38 | **49** (record) | ⬆ |
| Payer conversion | 0.22% | **0.34%** | ⬆ above the 0.25% Dec-1 target |
| ARPPU | 75 | 41 R$ | more, cheaper buyers (Hint) |
| Stickiness | 7.6% | 6.0% | ⬇ (MAU grows faster than DAU) |
| Home-rec play-through | 5.4% | 4.8% | ⬇ slightly |
| Home-rec bounce 0–60 s | 9.7% | **9.2%** | ⬆ better |
| Home-rec day-1 playtime | 12.5 | **12.7 min** | ⬆ |
| Client FPS / crash rate | 45.4 / 0.45% | 47.2 / 0.62% | crash rate up, watch it |

**New-player first session (Nov 4–5, 24,547 sessions, all post-update)** vs 2b (Oct 29 – Nov 4):
1 min **90.8%** (88.9) · 2 min **77.5%** (74.4) · 5 min **52.3%** (48.6) · 10 min **31.1%** (27.7) · 15 min **19.9%** (16.8) · 20 min **12.6%** (10.2) · 30 min **4.2%** (3.6).
Every point of the curve improved: the update helped minutes, not yet D1.

**Players by source (Oct 30 – Nov 5, unique):** Ads 46.8k (42%) · Home rec **25.9k (23%)** · Continue 13.6k · Others 7.9k · Friends 6.8k · Cross-game 4.5k · Search 3.9k.

**Revenue by product, Nov 5–6 (partial):** Rainbow Key 796 · Rainbow Carpet 418 · Speed Coil 303 · Become Rat 278 · **Hint 263** (now #5) · REVIVE 128 · X-Ray 125 · Jail rat 122 · +1 Ticket 70 · Slap Glove 60 · See Rat 42 · avatar items ~200.
Rewarded/billboard ad revenue: 24 R$ (Nov 5, projected), 23 (Nov 6).

## 2b. Analytics snapshot — 2026-11-05 (Open Cloud API)

> Read on **2026-11-05 ~19:55 UTC** through the Studio MCP `open_cloud_invoke` tool (Analytics Query API), not through Creator Hub exports.
> Main window: **Oct 29 – Nov 4** (7 full UTC days). Daily numbers: [analytics/2026-11-05/opencloud-daily.tsv](analytics/2026-11-05/opencloud-daily.tsv).
> The 2026-11-03 update (Hint, Crowbar/Wires funnel steps, earlier playtime rewards) was **live from about 2026-11-04 01:00 UTC**:
> that's the first Hint sale. So Nov 4–5 is the first post-update data, and it's only about 1.8 days.

### Headline vs 2026-11-02

| Metric | 2026-11-02 snapshot | **2026-11-05** | Trend |
|---|---|---|---|
| DAU | 16.45k (Nov 1) | **17.18k (Nov 4)**, record | ⬆ |
| Peak CCU | ~101 live | **125 (Oct 29) → 210 (Nov 4) → 217 (Nov 5)** | ⬆ ×1.7 in a week |
| MAU | 187.8k (Nov 1) | **226.5k (Nov 4)** | ⬆ |
| Minutes per DAU | 9.6 | **10.2 (Nov 4)**, rising each day since Nov 1 | ⬆ |
| Avg session | 7.9 min | **8.5 min (Nov 4)** | ⬆ |
| D1 | 6–7.5% | 5.7–7.3% (Nov 3 cohort: **7.3%**) | flat |
| D7 | 0.3–1.0% | **1.2% (Oct 27–28 cohorts)** | ⬆ but still weak |
| Stickiness | 8.8% | 7.6% | ⬇ (ad players) |
| Share of players from Sponsored Ads | 69% (Oct 11 – Nov 1, by plays) | **46%** (unique players, Oct 29 – Nov 4) | ⬇ good |
| Share from Home Recommendation | 7.4% | **21%** | ⬆ ×3 |
| Revenue / day | ~1,050 | **1,273 avg; record 2,857 on Nov 4** | ⬆ |
| Paying users / day | 14–20 | **38 on Nov 4** (14–22 before) | ⬆ |
| Payer conversion | 0.08–0.13% | **0.22% on Nov 4** | ⬆ |
| Passes : dev products | 91.5 : 8.5 | **82 : 18** | consumables up |

### Engagement (Oct 29 – Nov 4)

- **DAU by day:** 12,736 · 14,361 · 16,260 · 16,451 · 14,279 · 15,335 · **17,184**. The week's average is 15.2k.
- **New users still in their first session** (86,253 sessions, Oct 29 – Nov 4, mostly before the update):
  1 min **88.9%** · 2 min **74.4%** · 5 min **48.6%** · 10 min **27.7%** · 15 min **16.8%** · 20 min **10.2%** · 30 min **3.6%**.
  The start of the curve is the same as on Nov 2, and the tail is slightly better (10 min 25.9 → 27.7%, 30 min 2.8 → 3.6%).
- **Cohort retention** (cohorts Oct 26 – Nov 4 combined): D1 6.6% · D2 2.9% · D3 1.6% · D5 1.2% · D7 1.1%.
- **Home-recommendation signals** (what the algorithm watches), Oct 29 → Nov 4:
  play-through rate **3.4% → 5.4%** · bounce in the first 60 s **13.7% → 9.7%** · day-1 playtime **10.9 → 12.5 min** · play days in days 2–7: 0.34.
  All four are improving, which explains Home Recommendation tripling.

### Discovery (Oct 29 – Nov 4)

| Source | Unique players | Share | Impressions (unique users) | Impression → play | D1 of players it brought (Nov 3) |
|---|---|---|---|---|---|
| Sponsored Ads | 50,159 | 46% | 448,376 | — | **4.0%** (worst) |
| Home Recommendation | 22,643 | **21%** | 201,528 | **16.0%** (was 5.7%) | **11.7%** (best) |
| Continue to play | 12,735 | 12% | 119,429 | 15.8% | — |
| Others | 7,622 | 7% | 912 | 8.9% | 9.4% |
| Friends | 6,487 | 6% | 10,124 | 64.1% | 8.4% |
| Cross-game | 4,590 | 4% | — | — | 10.6% |
| Search | 3,934 | 4% | 315,999 | **2.5%** (was 1.5%) | 5.8% |
| Search Ads | — | — | 18,151 | — | — |

- A player from Home Recommendation comes back the next day **3× as often** as a player from an ad (11.7% vs 4.0%).
- Search still gets 316k impressions and converts only 2.5%. *(Title/icon belong to the co-owner.)*

### Audience (unique players, Oct 29 – Nov 4)

- **Platform:** phone **76%** · tablet 18% · console 3% · computer 2.5%. **About 94% play on touch screens.**
- **Countries (players):** Mexico 10.4k · Indonesia 10.0k · USA 7.0k · Brazil 6.9k · Russia 5.5k · Kazakhstan 4.2k · Saudi Arabia 4.2k · Argentina 3.5k · Ukraine 2.6k · Philippines 2.5k · Peru 2.1k · Germany 1.8k.
- **Age:** 76% not age-checked · 21+ 9.4% · 9–12 5.0% · 13–15 3.4% · 18–20 2.8% · 16–17 1.7% · under 9 1.5%.

### Money (Oct 29 – Nov 4)

**Total 8,910 R$** (game passes 7,291 · dev products 1,612 · private servers 7). That's **1,273 R$/day**, and ARPDAU is 0.084.
Paying users: 141 user-days. ARPPU is 34–86 R$ per day.
Revenue values look like creator earnings after Roblox's cut: a R$9 Hint shows as 7 per sale.

**Revenue by country — the USA is 7% of players but 42% of revenue:**
USA **3,765** · Canada 872 · Germany 736 · Ukraine 393 · Colombia 366 · UAE 323 · UK 323 · Mexico 305 · New Zealand 278 · Denmark 213 · South Korea 170 · Malaysia 154.
Indonesia and Brazil (17k players together) are **not in the top 12**.

**By product:**

| Product | R$ | Product | R$ |
|---|---|---|---|
| Rainbow Key | **2,638** | +7,000 Cheese | 336 |
| Become Rat | **2,302** | Jail rat | 203 |
| Speed Coil | 487 | See Rat | 177 |
| Rainbow Carpet | 418 | Slap Glove | 120 |
| Become Rat + See Rat | 395 | +1 Ticket | 104 |
| Rainbow Key + Slap Glove | 393 | +10 Tickets | 91 |
| REVIVE | 342 | **Hint (new)** | 87 (Nov 4 alone) |
| X-Ray | 341 | Slowness / Blindness / Kill / Ice / Fling | 84 / 72 / 70 / 63 / 28 |
| +1,200 Cheese | 70 | Private server | 7 |

- Coin and ticket packs now sell (601 R$ together). They were added on about Oct 31.
- Nov 4 game passes alone made 2,270 R$, 4× a normal day. Probably a few big buyers; check it isn't a one-off.
- **Nov 5 so far** (realtime, until ~19:00 UTC): passes 1,299 · dev products 157 · avatar commission 187.
- **Ad billboard earnings:** 10 / 21 / 27 R$ on Nov 2–4 (Nov 5 projected at 20). That's tiny next to the rewarded-video estimate in TODO-growth.md.

### Economy (Cheese Coins, Oct 29 – Nov 5)

| Coins in | Coins out |
|---|---|
| Gameplay **4,021,385** · timed rewards 1,222,900 · IAP 8,200 | Shop **−78,900** |

The sink is **1.5% of the source** (it was 2% on Nov 2). Coins keep piling up.

### Funnels: before vs after the 2026-11-03 update

Chapter1 run funnel. Before = Oct 29 – Nov 2 · after = Nov 4 – 5. The "after" counts are bigger because they cover more sessions; compare the percentages.

| Step → next | Before | **After** | Note |
|---|---|---|---|
| Spawned → Tutorial done | 84.7% | 85.0% | |
| Cheese 1 → Cheese 5 | 80.4% | 81.0% | |
| **GreyKey → RedKey** | 45.4% | **46.5%** | Still the biggest wall: **53.5% quit here, even with the Hint** |
| RedKey → Crowbar | 84.9% | 90.4% | Step 8 now named |
| Crowbar → YellowKey | 99.8% | 94.7% | |
| YellowKey → Plank | 73.8% | 75.5% | |
| Plank → WhiteKey | 94.8% | 93.7% | |
| WhiteKey → BrownKey | 79.9% | 78.7% | |
| BrownKey → Hammer → BlueKey | 93.3% · 99.9% | 93.1% · 99.6% | |
| BlueKey → GreenKey | 74.0% | 70.6% | |
| **GreenKey → Wires** | 38.5% (unnamed) | **44.0%** | Second wall: **the wire puzzle itself**. 56% quit here |
| Wires → Escaped | 100% | **99.4%** | Elevator and collector are fine |
| **Spawned → Escaped** | **3.8%** | **4.3%** | Target 8%+ |

- **Hint:** 2,787 free hints used on Nov 4–5, plus ~13 paid hints on Nov 4.
  Even so, the Red key wall barely moved (45.4 → 46.5%). Players get to the room, but the hint may not explain *what to do* with the presses and levers.
- **Escape stats** (custom events, Nov 4–5): the average escape takes **1,263 s (21 min)** with **6.2 deaths** before escaping.
- **Tutorial (after):** grab GreyKey 25,013 → collect cheese **72.4%** → open door 66.9% → completed **63.9%**.
- **Playtime rewards (after; new timers 1/3/6/10/15 min):** 1 min 6,058 → 3 min **84.5%** → 6 min **65.3%** → 10 min **48.4%** → 15 min ticket **32.3%**.
  Before, only 4% reached the 35-min ticket. **This change worked.**
- Custom events now logging: OfferShown_JailRat, OfferShown_StayGift, OfferClaimed_StayGift, HintFree, HintBought, EscapeTime, DeathsBeforeEscape.

### Performance (Oct 29 – Nov 5)

Client FPS averages **44–46**. The client crash rate is 0.3–0.5% per 15 min. There are no spikes after the update.

### What this snapshot says (2026-11-05)

1. **The algorithm has started testing the game.** Home Recommendation went from 7% to 21% of players, and all four signals it watches improved. Peak CCU went from 125 to 217 in a week. Keep D1 and playtime rising so it keeps scaling.
2. **The two walls are now exact:** the Red key (53% quit) and the **wire puzzle** (56% quit, where 94% of players are on touch screens). Fixing these is still worth more than new content.
3. **Money comes from the USA and Western countries** (US + CA + DE + GB = 64% of revenue; the US alone is ~7% of players). Indonesia and LATAM bring playtime, not Robux, so rewarded ads are their monetization.
4. **Post-update D1/D7 aren't in yet.** The D1 of the first post-update cohort (Nov 4) lands on Nov 6, and D7 lands on Nov 11–12.

## 3. Diagnosis (2026-11-02)

1. **We don't lack traffic. We lack retention.** DAU is already in the top tier, but D1 is about 7%, D7 under 1%, and stickiness is falling. Ads keep buying players who play once.
2. **The maze has walls:** 55% of players quit between the Grey and Red keys, and 66% quit on the final unnamed step. Only **2.7% of players ever escape**. Most players never see a win, so they have no reason to come back.
3. **The first 5 minutes are weak:** only 48% of new players are still playing at 5 minutes, and the curve decays smoothly. They need tension and progress sooner.
4. **There is little reason to return:** daily rewards and tickets exist, but there's no long goal. Coins have nothing to buy except skins, and there are no quests, levels or chapters.
5. **Money:** 91% comes from one-time passes, about 0.1% of players pay, and there's no whale product and no coin sink. Indonesia (12% of MAU) and LATAM bring playtime more than Robux. Plus engagement payouts and cheap consumables are how those players earn money for us.

The step-by-step plan is in **[[Cheese Horror — TODO-growth|TODO-growth.md]]**.

## Changelog

- **2026-11-15:** Added snapshot 2e, the result of updates 3+4:
  - D1 10.9% and tutorial completion 73.6%;
  - the final puzzle was broken on v824 by an invisible DustMotes volume; the owner fixed it in v828;
  - paid traffic ended on Nov 8, so DAU fell to 10–12k;
  - ARPDAU fell 31%.

- **2026-11-05:** Added analytics snapshot 2b, pulled through the Open Cloud API (Studio MCP `open_cloud_invoke`). The 2026-11-03 update is confirmed **live since about 2026-11-04 01:00 UTC** (first Hint sale; funnel steps 8/16 now named Crowbar/Wires).
- **2026-11-06:** Added analytics snapshot 2c through the official Roblox Studio MCP server (`open_cloud_invoke`). First full post-update day (Nov 5): minutes/DAU 10.95, record 49 payers, Nov 4 cohort D1 6.9% (target 8% missed).
- **2026-11-06:** Built update 2 in Studio (not published): wire-puzzle touch assist, vault arrow, hint finds cheese, Red key in the tutorial, rewarded ads (revive + hint), Item Shop with Limited items until Nov 25, candy → coins 1:2, more coins and 2 rat tickets, event board with RSVP circle. Details in [[Cheese Horror — PUBLISH-LOG|PUBLISH-LOG.md]].
- **2026-11-06 20:32 UTC:** **Update 2 published** (plus Item Shop sections, coins → rat tickets 400:1 up to 3/day, ad shield and ad disclosures, new event id 2678164256515555941). Check the funnel and sales on Nov 8 and the D1 of the Nov 7 cohort on Nov 9.

- **2026-11-03:** Funnel steps 8 (Crowbar) and 16 (Wires) now log (`RemoteBank.ProgressStep` → `Analytics:FunnelOnce`). Added the **Hint** button (free once for new players, then product 3728003570 at R$9) that highlights the current target; for the Red key it lights the correct lever. Playtime rewards moved to 1/3/6/10/15 min, and the HUD Rewards button shows a countdown. Wrote [[Cheese Horror — MAP-LOGIC|MAP-LOGIC.md]]. Play-tested: no errors, hint targets correct, steps log once, collector OK. The hint now **clears itself** as soon as its objective changes (item picked up, key used), its target disappears, the player dies, or 25 s pass. **Not yet published.**

- **2026-11-02:** First snapshot. The rat rig rework landed the same day: the `Skin` part was removed from `RatRig`, skins are welded via `RatConfig.SkinAttachPart`, `FacingYaw` was added to skins, and the "1 ticket = X min" rule was added to the Rat window.
