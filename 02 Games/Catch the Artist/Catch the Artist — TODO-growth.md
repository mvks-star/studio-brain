---
type: source
tags: [snapshot, catch-the-artist]
status: snapshot
updated: 2026-11-20
source: "r-projects/Catch-the-Artist/TODO-growth.md"
---
> Снимок `r-projects/Catch-the-Artist/TODO-growth.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Catch the Artist]] · Репозиторий: [[r-projects]]

# Catch the Artist! — growth task list (v2)

v1 written 2026-11-15 (snapshot 2, lobby code). **v2: 2026-11-18** — snapshot 2b, match place code read
([[Catch the Artist — ARCHITECTURE|ARCHITECTURE.md]]), P0 list grew from 2 to 6. Not play-tested.

Legend: **[Claude]** = code in Studio / repo · **[You]** = Creator Hub, map, art, decisions ·
**[Both]** = you decide, I code. Scope: "fix the stats or add game modes so players don't get bored of one".

## P0 — broken right now (do before any new feature)

> **Status 2026-11-18: P0.1–P0.6 fixed in Studio, saved (lobby v2176, match v559), NOT published.**
> Plus 3 more found and fixed on the way: AFK button did nothing (lobby), free unlimited Swap via `ExecuteSwap`,
> in-round players could spectate canvases (imposter reads the theme). Details, tests, rollback:
> [[Catch the Artist — P0-FIXES-2026-11-18|P0-FIXES-2026-11-18.md]].
> **[You]:** convert `Configs` to a Package, play one 3+ player match, publish both places the same day.
> Open: empty leaderboards in the match, HALLOWEEN themes still in rotation, pay-to-win products (§5).

| # | What | Where | Owner | Effort |
|---|---|---|---|---|
| P0.1 | Same Cash packs give **2.5–4.5× less Cash** in the match than in the lobby; the same item product grants a **different chair** per place | both `ProductsConfig` | [Claude] + [You] decide the real amounts | 1 h |
| P0.2 | Dev products are **charged when nothing happens** (Double Reward with no reward, Become Imposter / Add Time / Kill All / Reveal Theme outside a round, Erase Drawing without a target) | match `MarketplaceController.ProcessReceipt` | [Claude] | 2 h |
| P0.3 | **Gift exploit:** the client sends which pass to grant (`SetGiftIntent` … `realGamepassId`); buying the cheapest gift can grant VIP | lobby + match `MarketplaceController` | [Claude] | 1 h |
| P0.4 | One failing `Init()` stops **every module after it** (only `require` is in `pcall`) | `Initialize` server + client, both places | [Claude] | 30 min |
| P0.5 | Imposter count/chance mismatch: queue uses 2 imposters at ≥ 7, the match at ≥ 8 → the % sold with 2× Imposter is wrong at 7 | lobby `MatchmakingManager` | [Claude] | 30 min |
| P0.6 | Analytics that lie: RoundsProgression mixes places and lifetime counts, SessionTime double-logged and reset on teleport, Quests step 1 mislabeled, Purchasing has no step 1, no economy/custom events | `FunnelTracker`, `QuestsManager`, both places | [Claude] | ½ day |

### P0.1 Config drift between places — [Claude], amounts by [You]
- Evidence (ARCHITECTURE §6): product 3610560854 = 2,500 Cash in the lobby, 1,000 in the match … 3610561062 = 450,000 vs 100,000.
  Product 3612445485 = Office Chair (lobby) vs Tree Stump (match); 3612445449 = Banana vs Crate.
  Lobby `RoundConfig` is a stale copy (DrawTime 10, wins 500/1000).
- Fix: one source of truth — make `ReplicatedStorage.Modules.Configs` a **Package** used by both places
  (or copy the agreed file to both and add a version string checked on boot).
- **[You]:** which Cash amounts and which chair per product are correct?
- Check: buy each Cash pack in both places in a test server → same amount; the chair you buy shows up in both shops.

### P0.2 Purchases granted without effect — [Claude]
- Evidence: match `ProcessReceipt` returns `PurchaseGranted` for `DoubleReward` even when
  `DoublePlayerReward` returns false (line 158), and for BecomeImposter / AddMoreTime / KillImposters /
  KillInnocents / RevealTheme / EraseDrawing without checking the round state.
- Fix: check the state **before** the prompt (hide/disable the button) and in the receipt return
  `NotProcessedYet` when the effect can't apply (Roblox retries; no charge if never granted). Record `PurchaseId`
  in the profile for consumables, not only in the in-memory `processedReceipts`.
- Check: buy Double Reward with no match reward in a test server → no Robux spent.

### P0.3 Gift pass chosen by the client — [Claude]
- Evidence: `SetGiftIntent.OnServerEvent(player, targetUserId, productId, isGamepassGift, realGamepassId)` stores
  the values as sent; `ProcessReceipt` grants `intent.RealGamepassId`.
- Fix: map gift product → pass on the server (`ProductsConfig.Gifts`), ignore the client's pass id, check the
  target is in the server and doesn't own it.
- Check: firing the remote with a wrong pass id grants nothing.

### P0.4 Loader stops on the first error — [Claude]
- Fix: `local ok, err = pcall(Module.Init, Module)` and `warn` on failure; log a custom event `InitFailed` with the module name.
- Check: play test, console has no `Error during loading`, and a forced error in one module doesn't stop the others.

### P0.5 Imposter count — [Claude]
- Fix: `MatchmakingManager` uses `RoundConfig.GetImposterCount` (≥ 8), one `BaseImposterChance` default (5, like the save template).
- Check: queue 7 players → each shows ~1/7 chance, not 2/7.

### P0.6 Analytics — [Claude]
- `RoundsProgression`: replace with an onboarding funnel logged **in the match** with a per-session id carried in
  TeleportData: Joined lobby → On pad → Teleported → Map vote → First drawing done → First vote → Match finished → Back in lobby.
- `SessionTime`: log once per server (remove the duplicate in `FunnelTracker:Init`), and add a custom event
  `SessionMinutesTotal` summed across lobby + match (carried in TeleportData).
- `Quests` step 1 from the UI-open remote; `Purchasing` step 1 = "Shop opened".
- Custom events: `QueueWaitSeconds`, `MatchLengthSeconds`, `MatchEnd` (winner, players, speed, map, mode),
  `LeftMidMatch` (stage), `ReturnedToLobby`. Economy events for Cash sources (match rewards, quests, packs) and sinks (shop).
- Check: one day later the funnels have no step bigger than the previous one; queue wait and match length appear in Creator Hub.

**After P0: publish both places the same day** (first publish since Oct 24–25), with a short update log in the description.

## Why this order (numbers)

| Metric | Value | Meaning |
|---|---|---|
| DAU | 54k (Oct 27–Nov 2) → 28k (Nov 9–13) → **25.4k (Nov 16)** | slide continues |
| Minutes / DAU, session | **15–16 / 11 min**, flat | the match itself holds people |
| D1 / D7 | **7.6–9.5% / ~0.9%** | nothing pulls them back |
| First session at 5 min | **62.7%** (bench 70%+) | |
| Quests completed but not claimed | **69%** | rewards are invisible |
| Home-rec impressions | 1.04M (Oct 31) → **0.26M (Nov 17)** | algorithm keeps pulling back |
| Peak CCU | ~580 → **~400** (Nov 17–18) | |
| Last publish | **Oct 24–25** | 3.5 weeks without an update |
| Audience | **99% 16+** | check the maturity label |

**Answer to "fix stats or add modes":** P0 first (1–2 days, it's money and data), then modes as the weekly
update. Modes go **inside the existing match vote** (it already has map + speed votes), never as separate pads.

## 1. First minutes (hypothesis: 5-min retention 62.7% → 70%)

- [ ] **Rematch in the same server** — [Claude]. The match server stops after one match and the Return button
  sends players to a random lobby (two loading screens per match, friends split). After the end screen:
  "Play again" (vote 10 s) → back to map vote in the same reserved server if ≥ 3 stay; else Return.
  `RoundSystem:Init` loop + `GameStateManager` end screen. Check: `MatchEnd` → next `MatchStart` in the same server.
- [ ] **Auto-queue on first join** — [Claude]. Rounds = 0 → put on the pad after spawn; "PLAY" button for everyone.
- [ ] **Shorter wait** — [Both]: start at 3 with 10 s; if a lobby server has < 3 for 30 s, move players to a fuller
  lobby. Decide after `QueueWaitSeconds` (P0.6) shows the real wait.
- [ ] **Quest rewards visible** — [Claude]: toast + red badge on complete; "Claim" popup on return. Target claim 31% → 70%.

## 2. Game modes (hypothesis: raises D1/D7 and min/DAU; gives a weekly update)

Build on what exists: `MapManager` already runs a 15 s vote with a map row and a speed row. Add a **mode row**
(3 random modes, or "mode of the hour"), and a `ModeConfig` table read by `RoundSystem`
(draw time, imposter count, theme rule, canvas rule, vote time).

| # | Mode | What changes | Why |
|---|---|---|---|
| 1 | **Blitz** | 20 s draw, 15 s vote (Fast today is 45 s) | short matches, more rounds per session |
| 2 | **Double Trouble** | always 2 imposters from 6 players, they see each other | chaos |
| 3 | **Decoy Word** | imposter gets a close word ("cat" vs "tiger") and doesn't know they're the imposter | fresh twist |
| 4 | **Brush Curse** (modifier) | one rule per stage: one line only, mirror, 3 colours, tiny canvas, limited ink | cheap variety, clips |
| 5 | **Last Guess** | voted-out imposter gets one guess of the theme to steal the win | comeback tension |
| 6 | **Friends room** | private server code, host picks mode | co-play |

- [ ] **[You]** pick the first 2 (suggest Blitz + Brush Curse: no new art).
- [ ] **[Claude]** mode row in the vote + `ModeConfig` + `mode` in `MatchEnd`.
- [ ] One mode per week (Plan Sat · Build Mon–Wed · Test Thu · Beta Fri · Launch Sat).

## 3. Come back tomorrow (hypothesis: D1 → 12%, D7 → 2%)

- [ ] Daily quest tied to the mode of the day — [Claude].
- [ ] Streak + tomorrow's reward shown on join (check `DailyRewardsManager` UI) — [Claude].
- [ ] Weekly theme pack in `ThemeConfig` (e.g. "Winter") + one cosmetic per week — [Both].

## 4. Discovery

- [ ] Publish with "NEW MODE" in the icon/title and an update log — [You].
- [ ] Check the maturity label (99% of players are 16+) — [You].
- [ ] Like prompt after a won match (81.4% → 85%) — [Claude].
- [ ] No ads until D1 ≥ 12% — [You].

## 5. Money (after 1–3)

- [ ] Review pay-to-win products in a social-deduction game: **Kill All Innocents/Imposters, Reveal Imposters,
  Become Imposter, Nuke** decide the match for one buyer — the other 9 players lose for it. Hypothesis: they hurt D1
  of the losers more than they earn. Measure with `MatchEnd` (was a kill/reveal product used?) and D1 split. — [Both]
- [ ] Mode cosmetics, rewarded video for "reroll the vote" — [Both].

## 6. Measure

- [ ] Snapshot 3–4 days after each publish; compare with README §4 baseline.
- [ ] Targets by 2026-12-01: D1 12%, 5-min 70%, quest claim 70%, home-rec impressions > 0.6M/day.

## Order

1. P0.1–P0.6 → publish both places.
2. Rematch in same server + auto-queue + quest badge → publish.
3. Mode row + Blitz → publish Saturday; then one mode per week.
4. Snapshot, plan v3.
