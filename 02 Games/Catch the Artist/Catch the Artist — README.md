---
type: source
tags: [snapshot, catch-the-artist]
status: snapshot
updated: 2026-11-20
source: "r-projects/Catch-the-Artist/README.md"
---
> Снимок `r-projects/Catch-the-Artist/README.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Catch the Artist]] · Репозиторий: [[r-projects]]

# 🎨 Catch the Artist!

| | |
|---|---|
| Universe | 10381189313 · group "Catch the Artist!" (verified) · created 2026-06-23 |
| Places | Lobby **129928276175025** (root, 50 players/server) → match **128116595643194** "Game" (reserved server, 3–12 players) |
| Genre | Party & Casual / Minigame · social deduction + drawing |
| Plan | [[Catch the Artist — TODO-growth|TODO-growth.md]] — **P0 list at the top** |
| Code | [[Catch the Artist — ARCHITECTURE|ARCHITECTURE.md]] — both places, match flow, products, config drift |
| Raw data | [analytics/2026-11-15/](analytics/2026-11-15/opencloud-daily.tsv) · [analytics/2026-11-18/](analytics/2026-11-18/opencloud-daily.tsv) (Open Cloud) |

## 1. What the game is (lobby read 2026-11-15, match place read 2026-11-18)

- **Core loop:** everyone gets a secret theme and draws it; one player (two at 8+ players) is the
  **Imposter** and doesn't know the theme. Each stage: theme 8 s → draw **45 / 60 / 90 s** (speed vote) →
  vote (20 s + 3 s per player) → ejection. Stages repeat until the imposters are out or equal the innocents.
  Imposter abilities: Peek (8 s cd), Freeze (20 s cd), Spill (30 s cd, radius 60), Swap.
  Before the match: **map vote** (3 of 7 maps) and **speed vote**. Full flow in [[Catch the Artist — ARCHITECTURE|ARCHITECTURE.md]] §4.
  *(Correction to the 2026-11-15 read: "10 s per stage" came from the stale lobby copy of `RoundConfig`.)*
- **Lobby:** one teleport pad (`Workspace.Teleport`, tag `Teleport`) → `MatchmakingManager` waits for
  **3+ players**, 20 s timer (5 s when full at 12), then `TeleportAsync` to a reserved match server.
  "Waiting For Players..." below 3. Invite prompt after 5 s alone (100 Cash for inviting).
- **One ruleset.** Only map and draw speed can be voted; no modes or modifiers. One match per server, then the
  Return button sends players to a lobby.
- **Progression / meta:** Cash → cosmetics (Chairs, Pens, Titles, Animations), Rounds leaderboard,
  daily + weekly quests (3 each, `QuestsConfig`), daily rewards, practice canvas, obby, AFK zone.
- **Money:** passes VIP, 2× Cash, 2× Imposter, Color Wheel (+ gift versions), Cash packs (5),
  Next Imposter ticket, Starter/Epic/Ultra packs, Claim-all, Claim-all-quests, item products.
  In Studio (`ServerStorage.WispPack`): Wisps, Eggs, limited stands (Jack-o-Wisp 666 R$,
  Archangel Wisp 888 R$, Super Evil Pen 299 R$) — **not confirmed live**, see §3.
- **Analytics in code:** `FunnelTracker` funnels `SessionTime`, `RoundsProgression`,
  `InnerRoundPhases`, `Purchasing`, `Quests`. No economy events, no custom events.

## 2b. Analytics snapshot — 2026-11-18 (Open Cloud API)

> Read **2026-11-18 ~14:35 UTC**. Full days to **Nov 16**; Nov 17–18 have CCU and impressions only.
> Daily numbers: [analytics/2026-11-18/opencloud-daily.tsv](analytics/2026-11-18/opencloud-daily.tsv).
> **Still no publish** (live Game 546 / lobby 2150). The lobby is now named "🎨 Catch the Artist! **[16+]**".

| Metric | Nov 9–13 (snapshot 2) | **Nov 14–16** | Trend |
|---|---|---|---|
| DAU | 28.2k avg | **37.8k · 34.0k · 25.4k** | weekend bump, then the lowest Monday since Oct 25 |
| Minutes / DAU | 14.9–15.4 | **14.9 · 15.8 · 15.6** | flat ✅ |
| Avg session | 10.9–11.2 | **11.0 · 11.1 · 11.3 min** | flat |
| D1 (cohort) | 8.8–9.5% | **8.2% (Nov 14) · 7.6% (Nov 15)** | ⬇ weaker |
| Revenue / day | 7.0k | **7.8k · 8.3k · 7.9k R$** | ⬆ slightly |
| Paying users | 140–173 | **178 · 173 · 123** | |
| Peak CCU, match + lobby | ~520–670 | 568 · 562 · 460 → **399 (Nov 17) · 388 (Nov 18, partial)** | ⬇ −30% in 3 days |
| Home-rec impressions / day | 0.37–0.46M | 0.53M · 0.42M · **0.30M · 0.26M (Nov 17)** | ⬇ new low (1.04M on Oct 31) |

**Audience:** about **99% of daily players are 16+** (Nov 15: 34,008 of 34,353 with a known age; 21+ alone is 45%).
Under-16 players are ~200–330 a day. This was already true on Nov 10, so the "[16+]" name didn't cut the audience —
the experience already only reaches 16+ accounts. **[You]:** check the maturity/content label in Creator Hub;
if it's set higher than the content needs, it closes the game to most of Roblox.

**Read:** players who come still play the same 15 minutes. The algorithm keeps cutting impressions, D1 is drifting
down, and there has been no update for 3.5 weeks. Same bottleneck as snapshot 2, a bit worse.

## 2. Analytics snapshot — 2026-11-15 (Open Cloud API)

> Read **2026-11-15 ~19:10 UTC** through the Studio MCP `open_cloud_invoke` (Analytics Query API).
> Main window **Nov 7–13** (last full days). Nov 14–15 only have CCU.
> Daily numbers: [analytics/2026-11-15/opencloud-daily.tsv](analytics/2026-11-15/opencloud-daily.tsv).

### Story in one paragraph

A huge burst **Oct 19–24** (DAU 0.74–1.45M, peak CCU ~28k in matches + 3.5k in lobbies) ended on
**Oct 25**. Since then it's a steady slide: DAU **54k/day (Oct 27–Nov 2) → 28k/day (Nov 9–13)**,
peak CCU **~1.5–2k → ~450–580**. Engagement per player is **fine and flat** (15 min/DAU, 11 min
session), so this isn't a broken build. The algorithm is showing the game less (home-rec
impressions **1.04M → ~0.41M/day**), D1 dropped from **~12% to ~8.5%** on Nov 6, and **nothing has
been published since Oct 24–25** (3 weeks). Players get one mode and no news.

### Headline

| Metric | Oct 27 – Nov 2 | **Nov 9–13** | Benchmark (rule of thumb, not official) |
|---|---|---|---|
| DAU (avg) | 54.3k | **28.2k** (−48%) | — |
| Peak CCU, match + lobby | 1.1–2.4k | **~520–670** · live 471 on Nov 15 | — |
| CCU check `DAU × min ÷ 1440` | | 28.2k × 15.2 ÷ 1440 ≈ **300 avg** (peak ≈ 2× avg ✅) | |
| Minutes per DAU | 14.5–15.9 | **14.9–15.4** | ok |
| Avg session | 10.9–11.6 | **10.9–11.2 min** | ok |
| D1 | 9–11% | **8.8% · 9.2% · 9.0% · 9.5%** (Nov 9–12 cohorts); 12.1–12.5% on Nov 3–5 | weak < 10%, healthy 15%+ |
| D7 | 0.7–1.2% | **0.8–1.0%** (to Nov 6) | weak < 2%, healthy 5%+ |
| Home-rec impressions / day | 0.68–1.04M | **0.37–0.46M** | shrinking |
| Home-rec play-through (RFYPlayThroughRate) | 1.2–1.6% | **1.55–1.67%** | flat (was 2.6–3.2% during the burst) |
| Revenue / day | 13.6k R$ | **7.0k R$** | follows DAU |
| Paying users / day | 268–294 | **140–173** · payer CVR ~0.5–0.6% | ok |
| Like ratio | | **81.4%** (13,944 / 3,192) | weak < 75%, healthy 85%+ |
| Favorites / visits | | 204k / 38.1M | |

### Where players come from (unique plays, Nov 9–13 avg/day)

Home recommendation **11.5k** · Continue **10.7k** · Friends 3.8k · Others 2.9k · Search 1.4k.
**No sponsored ads** in the whole window. Cross-game ≈ 0.

D1 by first-play source (Nov 9–12 cohorts): **Search 13–17%** · Home rec 8–9% · Friends 7–8% · Others 8–10%.
Players who search for the game come back twice as often as home-rec players.

### What happened on Nov 6

D1 fell on **every** source at once (home rec 12.7% → 7.7%, friends 10.8% → 7.5%) and peak CCU
dropped 1,926 → 632. **It wasn't a publish:** the same place versions (Game 546, lobby 2150) ran
before and after. There was a one-off spike at **Nov 5 23:30 UTC** (game CCU 2,136, lobby 302) and
then the level reset. Cause is not confirmed — possibly the end of an event/limited/creator video
that gave people a reason to come back. **[You]:** check what ended or was posted around Nov 5–6.

### New-player first session (Nov 7–13, 89,981 sessions)

30 s 93.3% · 1 min 86.8% · 2 min 79.9% · 3 min 75.1% · **5 min 62.7%** · 10 min 39.8% ·
15 min 25.0% · 20 min 15.8% · 30 min 6.6%.
Smooth decay, no cliff (no single bug). Steepest stretch is **3–10 min** (~5 pp per minute) —
that's the first match ending and the trip back to the lobby. Benchmark for 5 min: 70%+.

### Custom funnels (Nov 7–13)

| Funnel | Steps | Read |
|---|---|---|
| RoundsProgression | Joined lobby 120,565 → 1 round 51.1% → 2 rounds 43.3% → 3 rounds 47.5% | **Not usable** (found 2026-11-18): step 1 = every lobby join, steps 2–4 = a player's first 3 rounds *ever*, logged in another place with another session id. See ARCHITECTURE §7 |
| InnerRoundPhases | Stage-1 vote 371,678 → stage 2 68.6% → stage 3 62.2% | Mixes "game ended early" with "player quit"; no end reason logged |
| Quests | "Opened" 139,821 → 1st completed 44.4% → **1st claimed 31.1% of completed** | **69% finish a quest and never claim the reward.** Step 1 is logged on every quest sync, not on opening the menu |
| SessionTime | logged twice (FunnelTracker + QuestsManager), resets on each teleport | only measures lobby time |
| Purchasing | step 1 "Base Chair" is never logged | funnel unusable |

## 3. Code notes (lobby, Studio version 2166 = unpublished edits after 2150)

- `MatchmakingManager.getImposterCount` gives **2 imposters at ≥ 7 players**, `RoundConfig.GetImposterCount`
  at **≥ 8**. The "Imposter chance %" shown in the queue (and boosted by the paid 2× Imposter pass)
  is wrong for 7-player queues. Default `BaseImposterChance` is 5 in matchmaking and 10 in LobbyService.
- One teleport pad, `MIN_PLAYERS = 3`. At ~90 lobby CCU spread over 50-player servers, a server
  often has fewer than 3 people on the pad → "Waiting For Players...". Queue wait time isn't logged.
- No `LogEconomyEvent` / `LogCustomEvent` anywhere → no Cash sources/sinks, match length,
  queue time or quit reason.
- `ServerStorage.WispPack` (Wisps, Eggs, limited stands, Archangel cutscene) and
  `InventoryBackup_2026_10_24` are in Studio. Universe `updated` = 2026-11-15 18:55 UTC, so
  something was published/changed today; it isn't in the numbers yet.

## 4. Baseline for the next review

DAU **28.2k** · min/DAU **15.2** · session **11.0** · D1 **~9%** · D7 **~0.9%** · 5-min **62.7%** ·
peak CCU **~580** (match 470–570 + lobby 75–100) · revenue **7.0k R$/day** · payers **~160/day** ·
home-rec impressions **~410k/day** · like **81.4%**.

## Changelog

- **2026-11-15:** folder created. Snapshot 2 (Open Cloud), code read of the lobby place, plan v1.
- **2026-11-18 (later):** P0.1–P0.6 fixed in Studio + 3 more security/bug fixes, saved as lobby v2176 /
  match v559, not published — [[Catch the Artist — P0-FIXES-2026-11-18|P0-FIXES-2026-11-18.md]].
- **2026-11-18:** snapshot 2b, match place read, [[Catch the Artist — ARCHITECTURE|ARCHITECTURE.md]] added, P0 list expanded (plan v2).
  §1 corrected (draw time, map/speed vote); RoundsProgression funnel marked unusable.
