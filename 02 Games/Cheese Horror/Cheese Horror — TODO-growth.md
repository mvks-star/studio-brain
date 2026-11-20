---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/TODO-growth.md"
---
> Снимок `r-projects/Cheese-Horror/TODO-growth.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# Cheese [Horror]: grow players and revenue (task list v1)

Written **2026-11-02**. It is based on Creator Hub exports for 2026-10-11 → 2026-11-01, public API stats from 2026-11-02, and the Studio build from 2026-11-02 (play-tested, clean start).
Method: the `roblox-game-growth` skill (mvks-star/rstudio-skills).

Legend: **[Claude]** = code in Studio · **[You]** = Creator Hub, map, art, decisions · **[Both]** = you decide, I code.
**Out of scope:** title, icon, thumbnails and ads belong to the co-owner. They appear here only as "pass on" notes.

## Update 5 — built 2026-11-15, not published yet

- ✅ Revive window is **12 s** (was 7 s; the owner thinks 15 s was too long to decide).
- ✅ **Mode analytics.**
  - The funnel `Mode_<Id>`: Play → Cheese 1 → Half cheese → All cheese → Escaped.
  - Events: `Mode_<Id>_Death` (value = cheese held) and `Mode_<Id>_Revive`.
  - The older events are still logged too: `Mode_<Id>_Play` and `_Escape`.
  - Numbers since Nov 11 17:00: Shifting Maze **5,219 plays → 215 escapes (4.1%)**, rotating modes **4,821 → 179 (3.7%)**. The funnel will show where players die.
- ✅ **Pre-publish check** `ServerStorage.QA.PrepublishCheck`:
  - `Run()` in Edit and `RunPlay()` on the Server while playing;
  - it catches invisible volumes between the player and anything clickable or prompt (the Nov 11 bug: 12 tiles flagged), missing key pieces, leftover test folders, and toolbox scripts.
- ✅ **Chapter 2 "THE RAT LAB"**: see [[Cheese Horror — CHAPTER2|CHAPTER2.md]].
- Mode decor: on hold (the owner didn't like the samples).
- Paid ads: not now (owner).

### Making money in modes: concrete list

Done now, using **existing products** (no new products needed):

1. **REVIVE keeps your cheese in modes.**
   - Dying on an arena with cheese now **always** offers REVIVE ("Press REVIVE to keep your 3/12 cheese!").
   - After a revive the arena and the cheese come back.
   - This fixed a bug: a revive later than 1 s used to drop the player on the arena with no `Arena` attribute and no cheese.
   - Paid, free and ad revives all work the same.
2. **Hint in modes** (Hint product, plus the free hint from an ad): the arrow points to the nearest cheese, and to the exit once you have all of it.

Proposals that need new products in Creator Hub (the owner sets prices; I write the code):

| # | Product | Type, price | What it does | Why it sells |
|---|---|---|---|---|
| 3 | **Cheese Magnet** | Dev product, 25 R$ | For 20 s, pulls in every cheese within 40 studs (modes and Chapter 2) | A quick win when the rat is close; you buy it again and again |
| 4 | **Mode VIP** | Pass, 149 R$ | ×2 coins in modes, the fast bonus always counts, a gold name on the exit sign | Players who spend hours in modes get a "forever" purchase |
| 5 | **Skip Keycard** (Chapter 2) | Dev product, 19 R$ | Gives the next keycard straight away | Story progress; the same reason Hint is our #3 product |
| 6 | **Jail rat on arenas** | Existing "Jail rat" | Make it work on arena rats too (check the code) | No new product, it just sells in modes as well |
| 7 | **Speed Coil only in Coin Frenzy** | Existing pass | Lift the ban in that one mode | Speed Coil sales fell 86% because of the ban in modes |
| 8 | **"Start with +2 cheese"** | Rewarded ad | Watch an ad, start the mode with 2 cheese | Ad revenue (~250 R$/day now) plus a gentler start |

## Verdict and update 5 — 2026-11-15 (README section 2e)

What updates 3+4 gave us:
- **D1 10.9%** (best ever);
- **12 min/DAU** (target reached);
- the tutorial is now completed by **73.6%** of players (was 47.9%), because the capsule fixed the Red-key drop.

The problems:
- the final puzzle was broken on v824 for 2.5 days (now fixed);
- paid traffic ended on Nov 8;
- money per player fell 31%.

Next, in order:

1. **[Claude] Analytics for modes (P0).**
   - A funnel `Modes_<Id>`: Play → Cheese 1 → Cheese half → All cheese → Escaped. Plus a `ModeDeath` event.
   - Without it we can't tell whether modes keep players. ~1 hour.
2. **[Claude] Safety check on every publish.**
   - A play-test script that clicks every puzzle tile (ClickDetector) and fires every key prompt in Chapter 1, then reports what failed.
   - The Nov 11 break would have shown up in 1 minute.
3. **[You → co-owner] Turn paid ads back on.**
   - The game is at its best now: D1 10.9%, 12 min/DAU, the tutorial fixed. Every ad player is worth more than before.
   - Home Recommendation is coming back (8.2k on Nov 14) and ads speed that up.
4. **[Both] Money in modes.** Players spend time in modes, where passes like Speed Coil and Carpet are banned, so they buy less. Options:
   - **Mode Revive** (dev product): respawn in the arena with your cheese kept;
   - **x2 mode coins** (pass);
   - **Hint in modes**: an arrow to the nearest cheese and the exit.
   - Check after Nov 14–15 revenue is processed: if ARPDAU comes back to ~0.16 once the puzzle is fixed, this is lower priority.
5. **[You] Decor samples for the modes** (`ServerStorage.ModeDecorSamples`): pick which ones go into the maps.
6. **[Both] Chapter 2.** D7 is still 0.9–1.3% against the 1.5% target. Chapter 2 is the main lever for D7.
   - Look at it once the Nov 12+ D7 cohorts are in (Nov 19–20).
7. **[Claude] REVIVE**: sales are down 52% since the window became 7 s.
   - If Nov 14–15 confirm it, set 10 s: a compromise between pace and money.

## Verdict and update 4 — 2026-11-10 (README section 2d)

**Update 2 worked.** D1 came in at 8.0–8.6% (target met), minutes per DAU reached 11.9, and revenue hit a record 3,879 R$ with 98 payers.
Rewarded ads now add ~150–350 R$/day. The escape rate went from 4.3% to 6.5%, and Home Recommendation (37%) now brings more players than paid ads (24%).
Update 3 (modes) is live since Nov 10 16:45 UTC. Judge it on Nov 12–13; don't touch the modes before then.

**Update 4 (build Nov 10–13, ship ~Nov 13–14), besides modes, in this order:**

1. **[Claude] Tutorial: lever → Red key (32% lost, the biggest single drop now).** 71.4% pull the lever, but only 48.6% grab the key.
   Find out why: does the plate drop when the lever is released, does the key sit under the plate, is the prompt reachable on a phone?
   Then fix it: the plate stays up for ~8 s after a pull, the key glows and gets an arrow, and the key can be picked up with a prompt. — `TutorialHandler`, `PressHandler`, `LeverHandler`
2. **[Claude] All ProximityPrompts → ExpressivePrompts UI + `RequiresLineOfSight = true`** (owner's request, 2026-11-10).
   - Today: the `ReplicatedStorage.Modules.ExpressivePrompts` module is in the game but **nothing uses it**. `StarterPlayerScripts.ProximityPromptScript` draws a custom default UI. 3 prompts on the SCP-pack seats have LOS off.
   - Prompts are created by code in `PressHandler`, `ValveHandler`, `LeverHandler`, `CrowbarHandler`, `HammerHandler` (client) and `ItemsService`, `CheeseService`, `ModeService` (server), plus 9 placed in Workspace (pass stands, seats).
   - Do: one client bootstrap calls `ExpressivePrompts.Init()` with a config in the game's colors (dark translucent panel, cheese-yellow progress bar, rounded corners, sounds), and it replaces `ProximityPromptScript` (keep a backup). Every prompt gets `Style = Custom`.
   - **No prompts through walls:** set `RequiresLineOfSight = true` on every prompt, in a shared helper (`PromptUtil.new(parent, props)`) used by all the scripts above and applied to the placed ones.
     LOS checks from the prompt's parent part. Where the parent sits inside a model (a lever inside its base, a key inside a frame), move the prompt to an Attachment on the visible face, or it will never show.
   - Check: walk the whole map on PC and in the phone emulator, and confirm every prompt appears only with a clear view, looks the same everywhere, and keyboard/gamepad/touch all work.
3. **[Claude] More rewarded-ad placements** (they already pay ~350 R$/day from 2 placements): daily reward ×2, +1 Rat Ticket once a day in the Rat window, skip the next playtime timer. The same rules apply: after the tutorial only, optional, shield while watching.
4. **[Claude] Remaining walls:** Blue → Green key (30% quit), White → Brown (23%), Yellow → Plank (25%). Use the hint as the fix: add a hint target for each item, and light the plank and hammer spots.
5. **[Both] Coin sink:** 8% of the source (was 1.5%). Add 2–3 coin items to the Item Shop (trails, flashlight colors) and a coins → Hint exchange (e.g. 300 coins, 2/day).
6. **[Claude] Low-graphics toggle** (FPS 45, 94% of players on touch).

**Then (update 5, ~Nov 20):** Chapter 2 or Endless, chosen by the Nov 12–13 mode numbers (MODES-PLAN.md section 2). D7 is still 0.9–1.3%, and only a longer goal will move it.

**[You]:** check the Nov 12 numbers with me. Limited items leave the shop on Nov 25; plan a "last days" notice for Nov 23.

## Status and next steps — 2026-11-05 (from the Open Cloud snapshot, README section 2b)

**The 2026-11-03 update has been live since about Nov 4 01:00 UTC.** First results after about 1.8 days:
playtime rewards worked (32% now reach the 15-min ticket, against 4% reaching the old 35-min one), minutes per DAU rose to 10.2, and Home Recommendation tripled to 21% of players.
The Red key wall did **not** move (46.5% get through, before 45.4%), even with 2,787 free hints used.

**Data to wait for (don't judge the update before these dates):**

| When | What | Target |
|---|---|---|
| **Nov 6** | D1 of the first post-update cohort (Nov 4) | ≥ 8% (was 5.7–7.3%) → **result 6.9% ❌** (README 2c); 5-min first-session 48.6 → 52.3% ✅ |
| **Nov 7–8** | Funnel with 3–4 days after the update | RedKey ≥ 55%, Wires ≥ 55%, escaped ≥ 6% |
| **Nov 11–12** | D7 of the Nov 4 cohort | ≥ 1.5% |

Don't wait idle: the next items don't depend on those numbers.

**Do now, in this order:**
1. **[Both] Wire puzzle (GreenKey → Wires, 56% quit).** 94% of players are on phones or tablets, and the puzzle is ClickDetector-based. Test it on touch in Studio's device emulator. Then make the wires easier to tap (bigger hitboxes, ProximityPrompt or tap-and-drag) and add a hint target for it. — `PuzzleHandler`
2. **[Both] Red key room (53% quit).** The hint points at the right lever, but players still fail. Watch 2–3 runs, then make what the press does obvious: a label or arrow on the plate, a sound or shake when the wrong lever is used, and the key glowing under the plate. — `PressHandler`, `LeverHandler`, `HintService`
3. **[You] Turn on rewarded video ads in Creator Hub.** Then I build the death-screen "watch → revive" and the daily ×2 (section 4). The billboard earns 10–27 R$/day; rewarded video is estimated at thousands per day.
4. **[You] P0.2 Halloween:** the `SPOOKY` code expires **today** (Nov 5). Decide on the candy shop. **Pass on to the co-owner:** remove 🎃 from the title.
5. **[You → co-owner]** Ad players come back worst (D1 4.0% vs 11.7% from Home Recommendation), and the USA brings 42% of revenue from ~7% of players. Suggest moving ad spend toward the US, CA, DE and GB, or lowering it.
6. **[Claude] Coin sinks (section 2).** The sink is 1.5% of the source: 4M coins came in this week and 79k went out.
7. **[Claude] Low-graphics setting** (section 0). Average FPS is 45, and 94% of players are on mobile.

## Why this order

| Metric (2026-11-02) | Value | Meaning |
|---|---|---|
| CCU | ~100 (16.4k DAU × 9.6 min ÷ 1440) | To grow, we need more **minutes** and more **returning** players |
| Plays from ads | 69% | Paid one-time players |
| D1 / D7 | 6–7.5% / 0.3–1% | Weak. This is the bottleneck |
| Still playing at 5 min (new) | 48% | The hook is weak (target 70%) |
| Minutes per DAU | 9.6 | Target 15–20 |
| Home-rec D7 | 3.4% (6× ads) | The algorithm's players are good. Retention keeps them coming |
| Search CTR | 1.5% | Title/icon (co-owner) |
| Non-English players | ~70% | Translation is cheap reach |
| Payer conversion / ARPDAU | ~0.1% / ~0.06 R$ | Low. 91% of revenue is one-time passes |
| Coin sink vs source | 2% | Coins are worthless, so coin packs don't sell |

Order: **broken → first minutes → come back tomorrow → translation → money → live-ops.**

## Already done (with evidence)

- ✅ Rat skins face the right way and the `Skin` part is removed from `RatRig`. Each skin has a `FacingYaw` attribute, and the attach part is set in `RatConfig.SkinAttachPart` (2026-11-02).
- ✅ The Rat window shows "1 ticket = 2 min as the rat", read from `EconomyConfig` (2026-11-02).
- ✅ Daily rewards (7 days, tickets on D2/D5/D7), playtime rewards, codes, offers, rat tickets with a queue, coin and ticket packs (added around 2026-10-31).
- ✅ Play-test on 2026-11-02: no `Init` errors, the AI rat spawns, funnel events fire.

## P0: check before anything else

### P0.1 Fresh-account run — [Both]
- [ ] Play the first 10 minutes on an **alt account** with a stopwatch. Note every moment with no feedback, every menu and every wall.
- [ ] Check the flashlight is in hand within 10 s. In the test on 2026-11-02, the dev account had no tool equipped after spawning. It may be an old save, but check it on an alt.
- [ ] Check every puzzle on **gamepad and touch** (ClickDetector-only puzzles fail there).
- Check: a written list of friction points becomes the first-minutes items below.

### P0.2 Halloween is over — [Both]
- [ ] Decide: keep the event shop until a set date, or turn candy into coins and hide the shop. The `SPOOKY` code expires 2026-11-05.
- [ ] **Pass on to the co-owner:** the title still has 🎃.

## 0. Progression walls (added 2026-11-02 from funnels; hypothesis: escape rate goes from 2.7% to 10%+, which raises playtime and D1)

The funnels show **where** players quit, not only how fast. Only 2.7% of players escape. 55% quit between the Grey and Red keys, and 66% quit on the last unnamed step. Fix these before adding content.

The whole key/door/lever chain is written up in **[[Cheese Horror — MAP-LOGIC|MAP-LOGIC.md]]**.

- [x] **Funnel steps 8 and 16 fixed (2026-11-03).** They were never logged: the crowbar is never consumed, and nothing logged the wire puzzle. Now the client sends `RemoteBank.ProgressStep` ("Crowbar" / "Wires"). The server takes only these two names and logs each once per run (`Analytics:FunnelOnce`). So the old "66% at step 16" was really **Green key → Escaped**. — `ItemsService`, `Analytics`, `CrowbarHandler`, `PuzzleHandler`
- [x] **Hint button (2026-11-03):** a permanent 3rd slot in `HUD.RightButtons` (the other 2 still rotate game passes). It's **free once** for a player whose tutorial wasn't done when they joined, then paid with dev product **3728003570** (R$9). It highlights the current objective's target, draws a beam from the player and shows a "💡 HERE" label for 25 s. For the Red key it lights the **correct lever** (the press whose plate covers the key). Logs `HintFree` / `HintBought`. — `HintService`, `HintClient`, `ObjectiveHandler:GetCurrent`
- [x] **Playtime rewards moved earlier (2026-11-03):** 1 min cola → 3 min coins → 6 min Slap Glove → 10 min coins → **15 min Rat Ticket**. The Rewards button title is now a countdown ("0:44") and shows "CLAIM!" when ready. — `RewardsConfig.Playtime`, `PlaytimeRewardsClient`
- ~~Checkpoints~~: not needed. Revives exist, doors stay open, and nothing is taken on death (owner, 2026-11-03).
- ~~Auto hint after 60 s stuck / stage rewards~~: dropped by the owner because they make the game too easy.
- [ ] **Medium walls** (25–27% quit at Plank, BrownKey, GreenKey; 20% at Cheese 1→5): watch them in the next funnel export now that the Hint exists. — [Both]
- [ ] **Green key → Escape (66% quit):** wires (ClickDetector) → elevator → 10 cheeses in the collector. Check gamepad and touch on the wire puzzle, and check how many players reach the end with fewer than 10 cheeses. — [Both]
- [ ] **Rewarded ad for the hint:** add "watch an ad = hint" next to the R$9 option (see section 4). — [Claude]
- [ ] **Low-end devices:** 7.7% of CCU are on Android phones with under 2 GB RAM, and FPS is 46. Add a "Low graphics" setting (fewer lights and particles, no WindShake). — [Claude] `SettingsClient`
- Check: re-export the main run funnel 3–4 days after shipping. Targets: RedKey step ≥ 70% completion, step 16 ≥ 60%, escaped ≥ 8% of spawned.

## 1. First minutes (hypothesis: 5-min retention goes from 48% to 60%+, which raises D1)

- [ ] **Rat encounter at 60–90 s** for new players: the AI rat or a scripted "rat passes the corridor" moment with chase music and camera shake. The first hit must not kill (`TouchDamage` 110 vs 100 HP; there is already a `spared` rule for the tutorial, so extend it to the whole first run). — [Claude] `RatService`, `RatAI`
- [ ] **Feedback on every pickup:** cheese pop, a "+1 🧀 3/10" counter bump and sound. — [Claude] `CheeseHandler`, UIMotion
- [ ] **Short skippable intro cutscene (≤15 s)** that shows the rat and the goal, using `Modules.Cutscene` (only a `TestRat` scene exists now). Track it with funnel steps `CutsceneStart → End/Skipped → FirstCheese`. — [Claude]
- [ ] **Contextual hints** only when needed (first locked door, first valve) instead of front-loaded steps. — [Claude] `TutorialHandler`
- [ ] **One rat for 20 players is too little tension.** Try 2 AI rats on full servers, or 12-player servers (the top competitors use 9–12). — [Both] `RatConfig`, place settings
- [ ] **Complete funnel:** spawn → tutorial done → 1st cheese → 5th → 1st door → 1st puzzle → 10th → escape, plus `LogCustomEvent` for run time and deaths per run. — [Claude] `Modules.Analytics`

## 2. Come back tomorrow (hypothesis: D1 goes from 7% to 12%+ and D7 from 0.7% to 2%+)

- [ ] **Daily + weekly quests** ("collect 30 cheese", "escape 2 times", "catch 3 players as the rat") that pay coins and tickets. — [Claude] new `QuestService`
- [ ] **Player level / escape count** shown over the head and on a board, as social flex. Give rewards at levels 5/10/20 (skins, trails, titles). — [Claude]
- [ ] **New map or chapter every 1–2 weeks.** Escaping unlocks "Chapter 2", which gives a long-term goal. — [Both] map is you, logic is me
- [ ] **Show the Day-2 promise on escape:** "Come back tomorrow: free Rat Ticket (be the rat for 2 min!)". The D2 reward is already a ticket; say so on the escape screen. — [Claude] `DailyRewardsClient`
- [ ] **Experience notifications** ("your daily reward is ready", "new chapter"). — [Both] Creator Hub plus `ExperienceNotificationService`
- [ ] **Coin sinks:** trails, flashlight colors, emotes, a "cheese radar" for one run and rat skins. Target sink ≥ 30% of source (now 2%). — [Both] prices from you

## 2b. Likes goal + event board (added 2026-11-04; hypothesis: like ratio goes from 70.9% to 80%+, which gets the algorithm to test us, see MARKET-2026-11-03.md)

- [ ] **Like-goal stand in the lobby** — [Claude] new `LikeGoalService` + `LikeGoalConfig`; stand model from [You]
  - SurfaceGui: "❤️ 812 / 1,000 likes → 2× Coins weekend for everyone", progress bar, the next goal after that.
  - Likes count: one server at a time polls the votes endpoint every ~60 s and shares the number through
    MemoryStore. HttpService can't call roblox.com directly, so it needs a proxy; decide which one before building.
  - Goals come from config, e.g. 1k → 2× coins 24 h, 2.5k → free Rat Ticket for everyone online,
    5k → new skin. After the last goal, the next one is computed automatically (+50%).
  - **Fires exactly once:** a DataStore record `{reachedGoal, eventStart, eventEnd}` is written with `UpdateAsync`.
    Only the call that raises `reachedGoal` starts the event. Live servers get it through MessagingService.
    A new server reads the record on start: it shows the event if `now < eventEnd` and never starts it again.
  - The reward is **server-wide only**. Never reward individual players for liking (we can't verify it, and Roblox
    may treat it as buying votes). Check Roblox's current rules before shipping.
  - The escape screen says "Liked the game? Help us reach 1,000 ❤️". Only players who finished see it.
- [ ] **Event board next to it** — [Claude] `EventBoardClient` + `EventsConfig`; art from [You]
  - Shows the active or next event: picture, title, countdown. Uses a placeholder picture when nothing is scheduled.
  - Fed by `EventsConfig`: scheduled 3–4-day events (2× coins, 2× candy, cheaper revives) and the weekly update note
    ("Thursday: Chapter 2"). The like-goal event appears here too.
  - Optional **"Notify me"** button: Roblox Experience Events (create the event in Creator Hub, then
    `SocialService:PromptRsvpToEventAsync`), so the reminder brings players back (D1/D7).
  - Shared helper `EventService:IsActive(name)` so coins, revives and so on read multipliers from one place.
- [ ] **Measure:** like ratio daily (public), plus whether D1 moves during events vs outside them.

## 3. Translation (hypothesis: non-English D1 rises to match English)

- [ ] Turn on automatic translation and **review Spanish, Indonesian, Russian, Portuguese and Arabic** (together ~65% of players). — [You] Creator Hub
- [ ] Route all code-set text (objectives, notifications, offer text, RichText) through `Translator`, so auto-translation catches it. — [Claude]
- [ ] Use short words and icons on buttons (younger players don't read). — [Claude]

## 4. Money (only after sections 1–2 are live)

Pain points → products. Mostly **consumables**, because cheap regions (Indonesia, LATAM) still buy R$5–20 items: REVIVE sold 115 times in October.

- [ ] **Starter pack R$19–29 (once):** 3 revives + 1 ticket + 500 coins. This is a loss leader that converts first-time payers. — [Claude] product + OfferService
- [ ] **Revive pricing ladder:** the first revive per run is R$5, the second R$15, then R$25. Add a "5 revives" pack. — [Claude] `ReviveModule`
- [ ] **One-run consumables:** Rat Repel (rat ignores you for 30 s), Cheese Radar (shows the nearest cheese), Speed Boost 60 s. — [Claude]
- [ ] **Purchase points where players stand:** death screen (revive + repel), escape screen (tickets / Become Rat), next to the hardest puzzle (hint), and at spawn. — [Claude]
- [ ] **Rat trial → pass upsell:** when a ticket rat's 2 min end, show "Stay the rat forever: Become Rat pass". Most of this already exists (`endedNotice`); make it a big offer. — [Claude] `RatFrameClient`, `OfferService`
- [ ] **Whale items (R$500–1,500):** "Golden Rat + trail + title" bundle, "VIP" (2× coins, VIP chat tag, exclusive skin), a private server price. — [Both]
- [ ] **Plus engagement payouts:** 34–50 Plus subscribers per day. Longer sessions pay automatically, so every minute added in sections 1–2 is also money. Optionally add a small "Plus" perk (daily bonus) to keep them. — [Claude]
- [ ] **Regional pricing:** Roblox price optimization is already changing prices (Become Rat sold at 199/115/79). Keep it on and review in 2 weeks. — [You]
- [ ] **Rewarded video ads (built-in Roblox, eligible, confirmed 2026-11-02).** These replace the billboard on the side of the map, which only adds impressions. Today that billboard is the only ad in the game. This is the biggest money lever for players who never pay (Indonesia, LATAM). — [Claude] new `RewardedAdService` + client prompts; [You] enable it in Creator Hub
  - Roblox estimate (Creator Hub, 2026-11-02): **1 / 2 / 3 ad views per user per day = 19k / 38k / 58k per week**, which is about 2.7k / 5.4k / 8.3k per day. That's roughly 0.19 per view at today's DAU.
  - Placements, in priority order:
    1. **Death screen:** "Watch ad → free revive" next to the paid R$5 revive. Limit it to 1 per run; later revives are paid only.
    2. **Daily reward:** "Watch ad → ×2 reward".
    3. **Rat window:** "Watch ad → +1 Rat Ticket", once per day. This also feeds the rat-trial → pass upsell.
    4. **Playtime rewards:** "Watch ad → skip the next timer".
    5. **Run start:** "Watch ad → Speed Coil for 3 min".
  - Rules: **no ads in a player's first session or the tutorial**, because they would hurt the 5-min and D1 numbers. Ads are always optional, never forced. Cap at about 3 per day per player, and log every ad offered, watched and rewarded with `LogCustomEvent`.
  - Trade-off: free revives eat some paid revive sales, but those were only about 537 R$ in all of October.
- [ ] **Pass on to the co-owner:** ads currently bring 69% of plays at 0.5% D7. Until D1 ≈ 12–15%, prefer targeting higher-paying regions (US, EU, Saudi Arabia) or lower spend.

## 5. Live-ops cadence

- Weekly: **plan Sat · build Mon–Wed · test Thu · beta Fri (Discord core players) · launch Sat**.
- Each update is one hypothesis with one target metric (written in the update notes).
- Watch small YouTube videos of kids playing for UI friction.

## 6. Measure

- [ ] Export the same CSVs **3–4 days after each update** into `analytics/<date>/` and add a dated snapshot to README.md.
- [ ] Targets for **2026-12-01**: 5-min retention 60% · D1 12% · D7 2% · minutes/DAU 14 · payer conversion 0.25% · ARPDAU 0.15 R$.

## Order (first 3 weeks)

1. Week 1: P0.1, P0.2, **name funnel steps 8/16 → fix the Red key wall and the final wall, add checkpoints and stage rewards, reschedule playtime rewards**, rat encounter at 60–90 s, pickup feedback, first-run no-kill.
2. Week 2: quests + level/escape count, coin sinks, D2 promise on escape, translation pass.
3. Week 3: starter pack, revive ladder, consumables at death/escape screens, rat-trial upsell, whale bundle.

## Rough projection (made 2026-11-02, a planning guess, not a promise)

Formula: CCU = DAU × minutes ÷ 1440, and revenue/day = DAU × ARPDAU. Ad spend is assumed unchanged.

| Scenario | DAU | Min/DAU | **CCU** | ARPDAU | **Purchases/day** | **+ Rewarded ads/day** | **Total/day** | **Total/month** |
|---|---|---|---|---|---|---|---|---|
| Now (Oct 26 – Nov 1), no rewarded ads | ~13–16k | 9.6 | **~100** | ~0.07 | ~1,050 | 0 | **~1,050** | ~32k |
| Now + rewarded ads (2 views/user) | ~14.5k | 9.6 | ~100 | ~0.07 | ~1,050 | ~5.4k | **~6.5k (×6)** | ~195k |
| Sections 1–2 shipped (D1 → 10%) | 18–20k | 12 | **150–170 (+50–70%)** | 0.12 | ~2,300 | ~7k | **~9.5k (×9)** | ~285k |
| Sections 1–4 working (D1 → 12–15%) | 25–30k | 15 | **260–310 (×2.5–3)** | 0.2 | 5–6k | ~13k | **~18–19k (×17)** | ~560k |
| Home rec takes over (algorithm scales) | 50–60k | 18 | **600–750 (×6–7)** | 0.25 | 12–15k | ~26k | **~40k (×38)** | ~1.2M |

The ads column uses Roblox's own estimate of about 0.19 per view (19k/week at 1 view/user/day, read from Creator Hub on 2026-11-02). It assumes 2–2.5 views per user per day. The real rate per view depends on country: Indonesia and LATAM pay less than the US. Check the real numbers after the first week of ads and update this table.

The biggest unknown is whether Roblox's home recommendation scales the game up. It does that only when D1 and playtime improve, which is why sections 1–2 come first.
