---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/PUBLISH-LOG.md"
---
> Снимок `r-projects/Cheese-Horror/PUBLISH-LOG.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# Cheese [Horror]: publish log and update chain

How we work: **ship → check the numbers in 1–3 days → ship the next one.** The game never sits still.

When each number becomes readable after a publish:

| Metric | Readable after |
|---|---|
| Funnel (where players quit), minutes per DAU, sales | next day |
| D1 (come back next day) of the publish-day cohort | 2 days |
| D7 | 8 days (runs in the background, we don't wait for it) |

## Published

| # | Live since (UTC) | What | Result (checked) |
|---|---|---|---|
| 1 | ~2026-11-04 01:00 | **Nov 3 update:** Hint button (free once, then R$9), playtime rewards 1/3/6/10/15 min with a countdown, funnel steps Crowbar/Wires, inventory + rat rework, economy (coins, rat tickets, coin/ticket packs) | Nov 5: minutes/DAU 9.2 → **10.95**, 5-min first-session 48.6% → **52.3%**, record **49 payers**, payer conv **0.34%**. D1 of Nov 4 cohort **6.9%** (target 8% — missed) |
| 2 | **2026-11-06 20:32** (place updateTime from Open Cloud) | **Wires & shop update**: wire assist on phones, vault arrow, Red key in the tutorial, rewarded ads (revive + hint) with ad shield, Item Shop (Limited / Items / Exchange), candy → coins, coins → rat tickets 400 : 1 (3/day), lobby event board. Full list below | **Checked 2026-11-10 (Nov 7–9):** minutes/DAU **11.9**, D1 **8.0–8.6%** ✅, record revenue **3,879 R$** and **98 payers** (Nov 9), rewarded ads **~150–350 R$/day**, escape rate 4.3 → **6.5%**, Red key 46.5 → 54.6%, wires 44 → 53%. New wall: **32% pull the tutorial lever but never grab the Red key**. README 2d |

Update 2's first full day is **Nov 7**, so that is the first clean day for numbers (Nov 6 mixes the old and new versions).

Update 2 contents:
- **Wire puzzle helps on phones/tablets** (`PuzzleHandler`): after 3 taps on one tile, the next tap puts it in the right position; when only one wrong tile is left, it turns into place by itself.
- **Arrow to the vault** (`CheeseHandler`): when the player has all the cheese and all keys are done, the tutorial arrow points to the cheese collector with "You have all the cheese! Bring it to the vault".
- **Hint finds cheese** (`HintClient`): after the last key, the hint points to the nearest cheese the player still needs; with all cheese it points to the collector.
- **Tutorial now includes the Red key** (`TutorialHandler`, `TutorialService`): Grey key → cheese → Grey door → "Hold the lever to lift the plate" (arrow at the correct lever) → "Grab the Red key". The flashlight is given when the Grey door opens. Tutorial funnel: steps 4 "Pull Lever", 5 "Grab RedKey", completed = 6. Note: Chapter1 step 2 "Tutorial done" now fires later (after the Red key).
- **Rewarded video ads** (`AdRewardService`, `ReviveClient`, `HintClient`): "FREE ▶ Watch ad" button next to the revive button, and a small ▶ button on the Hint tile. The reward is the same dev product (REVIVE / Hint) granted through ProcessReceipt. Only after the tutorial, 3 per placement per session, 20 s between ads. Logged: `AdOffered_*`, `AdResult_*`, `AdRewarded_<productId>`.
- **Halloween is over:**
  - The Halloween shop is now the **ITEM SHOP** (Zone2): Ocean header, coin pill, buy for Cheese Coins → **OWNED** (equip/unequip stays in Inventory).
  - Prices: Coin Magnet 1,200 (Rare), Ghost Potion 2,000 (Epic), and three **Limited** items (rainbow): Candy Bag 800, Pumpkin Radar 1,500, Witch Broom 3,000. Limited items are on sale until **Nov 25 inclusive** (until 2026-11-26 00:00 UTC), with a DD:HH:MM:SS timer on the card; the server checks the same date.
  - **Candy → Cheese Coins** at 1 : 2, once per player on join, with a notification.
  - Candy no longer spawns. Coin pickups went from 8–14 to **16–28** per spawn area and respawn faster (30–50 s). Rat tickets: **2** per map.
  - The `SPOOKY` code is removed. **Halloween Rat** skin costs 7,500 coins.
- **Event board in the lobby** (`EventBoard`, `EventBoardService`, `EventsConfig`, `EventRsvpHandler`): a wooden stand with "NEXT UPDATE IN.. 00:00:00:00" and the event name. It switches to the next event by itself when one ends. Standing in the circle opens the RSVP "Notify me" prompt, and the circle turns gold once subscribed. This replaces the auto prompt 20 s after joining, which was still pointing at Halloween Pt.2 (ended Oct 28).
  - The owner rebuilt the stand (green neon circle = `Part` + `Union` inside `RsvpZone`, beams, no Hint label). The script now finds the circle by itself and keeps the owner's colours.
  - Event: **2678164256515555941** "🌀 NEW MODES UPDATE", Nov 10 17:00 → Nov 14 20:25 UTC (the old id 9200795680308855434 is gone).
- **Item Shop sections** (added Nov 6 evening): **LIMITED** (rainbow title, "ENDS IN DD:HH:MM:SS" in the section header, the whole section hides after Nov 25), **ITEMS**, **EXCHANGE**.
- **Cheese Coins → Rat Ticket exchange** (`EconomyConfig.TicketExchange`, `HalloweenService` action `ExchangeTicket`):
  - Price: **400 coins = 1 ticket**. For comparison, a ticket for Robux costs about R$10–16, and that much Robux buys about 200 coins, so the exchange is 2× worse than Robux on purpose.
  - Limit: **3 per day**, resetting at 00:00 UTC. The limit is saved in the profile (`TicketExchange {Day, Count}`), so rejoining doesn't reset it.
  - The card shows "3/3 LEFT TODAY". When the limit is used up it shows "SOLD OUT" and "NEW IN HH:MM:SS".
  - Logged in economy as sku `TicketExchange`.

Verified in a Studio play test (2026-11-06):
- Shop: 5 cards, Limited timer "19:06:11:37", buying works (coins spent, item in backpack, button OWNED, second buy refused).
- Candy conversion fired (test account: 563,051 candy → +1,126,102 coins).
- Spawns: Coin 24/24, Ticket 2/2, no candy.
- Board: "NEW MODES UPDATE", 03:15:26:31 to Nov 10.
- Tutorial: steps 1 → 4 ("Hold the lever…", arrow at the correct lever) → finishes when the Red key arrives.
- No errors in the console.
- Nov 6 evening play test:
  - Shop sections: Limited 3 / Items 2 / Exchange 1, cards 132×192 px, 4 per row, and the list scrolls to the end.
  - Exchange: 3 exchanges went through (−400 coins and +1 ticket each), the 4th was refused, and the limit was still there after rejoining. The test account has 3 extra tickets.
  - The board shows the new event: "NEXT UPDATE IN.. 03:21:04:58".

**Not verified:**
- The wire-puzzle assist on a real touch device.
- The vault arrow at the end of a full run.
- The RSVP prompt and the rewarded ads: Studio can't show them, and Studio printed "Rewarded video ads are not enabled for this universe". Check rewarded ads are enabled in Creator Hub → Monetization → Ads. In the live game: if `AdOffered_*` events come in on Nov 7–8, ads are working.

Ads safety pass (Nov 6 night, before the publish, checked against the Roblox "Rewarded video ads" rules):
- **No damage while an ad plays**: `AdRewardService` sets the player attribute `AdShieldUntil` for the whole ad plus 3 s after. `RatService` and `TrollService` skip shielded players (troll purchases go to a random other player or are refunded as coins).
- **Revive shield**: 6 s, longer while an enemy rat is within 14 studs, up to 12 s (`ReviveModule.GiveShield`). Troll "Kill" can no longer kill through the shield.
- **Disclosure**: the revive ad button says "FREE REVIVE / ▶ Watch an ad", and the hint ad button has a "Watch an ad for a FREE hint!" label (part of the editable design `GUI.AdHintPreview.AdHint`).
- `RegisterAdOpportunityAsync` is called when an ad button appears (Creator Hub → Ads analytics).
- Limits are unchanged: 3 ads per placement per session, 20 s between ads, only after the tutorial.
- Verified in a play test: with the player glued to the AI rat, the ad shield kept them alive (HP stayed 100), and the revive shield extended to 12 s and then ended.

Backups of every changed script: `ServerStorage.ScriptBackups.Update_2026_11_06` and `Update_2026_11_07`.

## Update 3 — modes, built 2026-11-10 in Studio, publish planned Nov 11 (owner moved it from Nov 10)

The place updateTime of 2026-11-10 16:45 was **not** the modes publish. Backups: `ServerStorage.ScriptBackups.Update_2026_11_10`.

- **Modes = arenas next to the map.** Chapter 1 is untouched. `ModesConfig`: **Permanent = Shifting Maze**, **Rotation = Rat Rush → Lights Out → Coin Frenzy**, one every 12 h.
  - The server swaps the rotating arena on a live server and sends the players inside to the lobby with a notice.
  - Speedrun from the plan is folded into every mode: fast-escape bonus plus best time.
- **4 maps** in `ServerStorage.ModeMaps`. Only the permanent and the current rotating map are in `Workspace.ModeArenas` at a time.
  - Shifting Maze is the former TestMaze. Walls are now yellow SmoothPlastic with the cheese texture, and the crumbs are smaller and dimmer.
  - Rat Rush, Lights Out and Coin Frenzy are generated mazes in the same style: loops, 2×2 rooms, 8–12 mouse holes (6×7) with a warm light, light pools, an exit arch and a lobby pad.
- **Rats per arena:** `RatService:SpawnArenaRat` hunts only players with `Arena == id`, and the Chapter 1 rat ignores arena players. Rat Rush has 2 rats at speed 19.
- **Lobby:** the `GamemodesZone` circle is now purple, with a "GAME MODES / current mode / NEXT MODE IN" sign on `SignAnchor` and 7 levitating props.
  - The props came from the toolbox; their 3 scripts were deleted, and the `Levitate` client module animates them.
  - Stepping in opens the **GAME MODES** window (`GUI.ModesFrame`, UIKit): permanent mode PLAY, current mode PLAY + "ENDS IN", next 2 locked + "OPENS IN".
- **Counter:** the "🧀 0 / 8 CHEESE" pill is gone. The left `CheeseFrame` counter shows Chapter 1 (x/10) or the mode (x/8) by itself (`CheeseCounter`). Every pickup flies a 3D cheese (ViewportFrame) from the world into the icon, and the counter pops +1 when it lands.
- On an arena: a "← LOBBY" button, the Chapter 1 objectives hidden, the exit highlighted through walls once the cheese is collected; Lights Out = dark lighting + glowing cheese.
- Items shop zone tag: `HalloweenShop` → **`ItemsShopZone`** (same frame).

## Update 4 — in progress (started 2026-11-10, plan in TODO-growth.md "Verdict and update 4")

- **Red key = glass safe + 3 red buttons** (owner's choice, 2026-11-10, replaces the presses):
  - The key sits in a glass case. Pressing the 3 red wall buttons turns the lamps green, then the glass lifts.
  - Each player has their own safe (`RedKeySafe` client module). The key prompt stays off until the safe opens.
  - Tutorial step 4 is now "Press the 3 red buttons" (funnel name "Press Buttons"); the arrow and highlight point at the nearest unpressed button. The Hint does the same.
  - The presses are out of Room1; one is kept in `ServerStorage.FutureProps`.
- **2026-11-11: the safe became 2 glass capsules** (the owner rebuilt Room1 visually; this replaces the 3-button safe, and `RedKeySafe` is archived):
  - `Room1.RedKeyCapsule` covers the red key and `Room1.CheeseCapsule` covers a cheese. Both are tagged `GlassCapsule`, with attribute `Reward`, and `ModelStreamingMode = Atomic`.
  - Each capsule has `Glass` (union), `Button/ButtonPart` and `Wires`. One press per capsule.
  - Client module `GlassCapsule`: the prompt "Press" is added to `ButtonPart` automatically. It shows through walls (`RequiresLineOfSight = false`, attribute `AllowThroughWalls`).
  - After a press:
    - the button turns red;
    - the wires light up green neon (same colours as the lever wires);
    - 0.45 s later the glass breaks into ~70 small pieces with `GeometryService:FragmentAsync`; the pieces fly out, fade and are removed by Debris after ~3 s;
    - sparks, the IceBreak sound, and a short camera shake (within 45 studs).
  - Saved the same way as LeverHandler: `savedProgress` keyed by capsule. After a re-stream the capsule comes back already broken. Owning the red key also counts as broken.
  - Tutorial step 4 reads "Press the button to break the glass" and points at the key capsule's button. HintClient does the same. The API is the same: `IsOpen`, `NextButton`, `Changed`.
  - Play test 2026-11-11:
    - pressing breaks the glass and the key prompt comes on;
    - pieces spread on average 6.6 studs (up to 13) after 0.25 s;
    - a simulated re-stream keeps the capsule broken with no prompt;
    - no console errors.
  - Not seen live yet: how the camera shake feels.
  - **Cutscene (2026-11-11, the owner's request).** After a press the camera flies to the capsule, shows the glass breaking, and flies back:
    - timing: 0.45 s in, then the wires light up, the glass breaks, and the camera holds 1.5 s with a slight push-in; 0.5 s back;
    - player controls are off during the cutscene, and it stops if the player dies;
    - the camera stands ~12 studs from the glass on the player's side; if a wall is in the way, it picks another of 16 directions;
    - it doesn't play for saved (already broken) capsules;
    - switch it off with `CONFIG.Cutscene`.
  - Play test of the cutscene: on both capsules the camera stood 12.3 studs away, looked straight at the glass, and returned to Custom. No console errors.
- **2026-11-11: cutscenes, plank drop, final room, crystals** (backups in `ServerStorage.ScriptBackups.Update_2026_11_11`):
  - **New module `ReplicatedStorage.Modules.Cutscene`** (client):
    - `Play{focus, ignore, distance, height, inTime, hold, outTime, push, onArrive}`: the camera flies to the event, holds with a slight push-in, then flies back;
    - while it plays, player controls are off; death stops it;
    - the camera spot is picked on the player's side, out of the walls (16 directions);
    - `Shake(origin, deg, time, range)`.
  - **Capsules:**
    - now use the shared module;
    - the glass break sound is `SFX.GlassBreak` through SoundController.
  - **Levers** (`LeverHandler`): after the correct lever, the camera flies to the bucket, the wire lights up and the lava drains. No cutscene for saved levers.
  - **Plank** (`PlankHandler`): the plank no longer flies from the player. The camera flies to the bridge, then:
    - the plank drops from 9 studs with a tilt and a small bounce;
    - on impact: `PlankDust` (new VFXKit preset: brown dust cloud, ground dust ring, wood chips) every 5 studs along the plank, a small shake, and the PlankBreak sound.
  - **Final door** (`CheeseHandler.openVault`): 0.6 s after the last cheese lands, the camera flies to the vault and the door opens with the MetalDoor sound and a small shake.
  - **Final room** (elevator + puzzle), folder `Workspace.Maze.FinalRoomDecor`:
    - wood rafters over the open ceiling;
    - 4 hanging lamps over the existing light points, and one of them flickers sometimes;
    - an **EXIT** sign with 2 status lamps above the elevator. It's red until the puzzle is solved, then green (`ElevatorHandler` sets the player attribute `ElevatorUnlocked`; the new module `FinalRoomFX` repaints it);
    - a diamond-plate floor plate with hazard tape in front of the elevator;
    - 2 wall spotlights on the puzzle and the reference picture;
    - crates and rusty barrels in the corners, out of the path;
    - floating dust motes.
    - The owner's claw decal above the elevator was moved right to make room for the sign.
  - **Crystals:** 5 copies of the owner's `FloatCrystal` around the GamemodesZone circle, each with a dim glow.
    - `Levitate` has a new attribute `Wander` (radius): the item drifts smoothly around its spot (noise, no jerks) and leans a little the way it moves.
    - The crystals hang at 5.5–7.5 studs so they don't cover the GAME MODES sign.
  - **Play test 2026-11-11** (no console errors):
    - capsule: the glass breaks at 0.95 s and GlassBreak plays;
    - both lever systems: camera at ~17 studs, looking straight at the bucket, the lava drains and the wire is neon;
    - plank: it drops, 6 dust points, the bridge becomes solid, camera at ~18 studs;
    - vault: the cutscene starts after 10/10 and the camera stands at ~20 studs looking at the door;
    - crystals drift 1.6–4.3 studs in 6 s;
    - the EXIT sign goes red → green.
  - **Not seen live:** the dust and the camera moves by eye (Studio resets the camera after the test scripts, and the Daily Rewards popup covered the view), and the final room in play with real lighting.
- **2026-11-11 (later): mode UI, boost pads everywhere, decor samples**
  - Zone sign:
    - purple gradient on all 3 lines;
    - "NEXT MODE IN" and the timer are on separate lines;
    - the billboard is 14×7.4.
  - GAME MODES window:
    - CloseBtn and the "Chapter 1 is always open…" line are removed;
    - the rows lost their aspect constraint and now fill the width (346 px in the test).
  - Removed the `ModeHUD` ScreenGui ("← LOBBY"). You leave by EXIT or by dying.
  - Coin Frenzy: 20 cheese on the map instead of 30, respawn 7 s instead of 5.
  - Boost pads rebuilt (one invisible block plus a chevron Beam that moves forward) and added to every mode:
    - Shifting Maze 16 (replaced), Rat Rush 14, Lights Out 8, Coin Frenzy 8;
    - `ModesConfig` shares one `BOOST` setting.
  - Decor:
    - old Coin Frenzy decor moved to `ServerStorage.MapBackups`;
    - 17 prop samples built with ShapeKit beside the maps (`Workspace.ModeDecorSamples`), waiting for the owner's choice;
    - ShapeKit with 41 shapes installed in `ServerStorage.ShapeLibrary`.
  - Play test (no console errors):
    - the window has no close button and no info line, with 4 full-width rows;
    - the sign timer has its line break;
    - no ModeHUD;
    - Coin Frenzy had 20 cheese; it had 8 pads with beams, and a pad gave speed 20 → 32;
    - Shifting Maze had 16 pads and a pad gave 20 → 32.
- **2026-11-11: revive window and boost trail**
  - The revive button is clickable for **7 s instead of 15** (`ReviveModule.REVIVE_TIMEOUT`). The client takes the time from the server; in the test the button showed for 7.2 s.
  - The boost dash trail starts at the **UpperTorso** (Torso on R6), not the HumanoidRootPart:
    - 0.9 studs tall instead of 3.6, Lifetime 0.18 s, tapering at the end;
    - the speed streaks are smaller and come from the torso too.
    - Tested: the trail exists, its attachments are on UpperTorso, speed 32.
  - While editing I broke the ModeClient parse with an extra `)`. I caught it in the same test run and fixed it; no console errors after.
- **Update 5 — built 2026-11-15, NOT published** (backups in `ServerStorage.ScriptBackups.Update_2026_11_15`):
  - Revive window: 12 s.
  - Mode funnel and death/revive events.
  - REVIVE keeps your mode cheese. This also fixes the bug where a late revive left the player without the arena.
  - Hint in modes.
  - `ServerStorage.QA.PrepublishCheck`.
  - **Chapter 2 "THE RAT LAB"** ([[Cheese Horror — CHAPTER2|CHAPTER2.md]]): the lab arena, keycards and doors, the R-7 rat, the freight lift; entry from the elevator screen and from the GAME MODES window.
  - Play test: no console errors, and PrepublishCheck is all OK.
  - Not checked live: the CHAPTER 2 ▶ button after a full Chapter 1 escape, and several players in Chapter 2 at once.
- **All prompts:** the old `ProximityPromptScript` is archived. The `PromptSetup` module runs ExpressivePrompts in the game's colours (dark panel, cheese-yellow bar, Gotham Black) and sets `RequiresLineOfSight = true` on every prompt, including future ones. Exception: attribute `AllowThroughWalls`.
- Play test 2026-11-10:
  - Mode window rows and timers are correct.
  - PLAY sends you to the Rat Rush arena with the counter at 0/8; 3 pickups gave 3/8.
  - Both arena rats hunted; the rat killed the player, and after respawn Arena was cleared.
  - All 3 buttons opened the safe and the key prompt came on.
  - The prompts use the ExpressivePrompts UI.
  - No console errors.
  - **Not checked:** Lights Out and Coin Frenzy maps in play, the 12 h swap on a live server, the flying-cheese look on a phone, the tutorial highlight on a fresh account.

Done in Studio, **not published**. Backups are in `ServerStorage.ScriptBackups.Update_2026_11_10`.
- **Tutorial lever → Red key (32% lost).** Cause found: the funnel step "Pull Lever" is logged when the hint *appears*, so 32% saw "Hold the lever" and never got the lever to trigger. The lever is a **5 s hold**, any release resets it, Room1 has **3 presses** (only one covers the key), and nothing marked the right one in the dark.
  - `PressHandler`: new players (`TutorialCompleted == false`) hold **2.5 s**. Everyone else switches back to 5 s as soon as the tutorial completes. The lever prompts now have `RequiresLineOfSight = true`.
  - `TutorialHandler`: on step 4 the correct lever gets a yellow `Highlight` (AlwaysOnTop). It's removed on any step change or when the tutorial stops.
  - Play test 2026-11-10: hold = 2.5 with the tutorial unfinished, and the prompt still shows in front of the lever with line of sight on. No console errors. The highlight wasn't seen live: getting to step 4 needs a fresh account.

## Next in the chain

| # | Build | Ship | What | Target metric |
|---|---|---|---|---|
| 3 | Nov 7–9 | **Nov 10 17:00 UTC** (event "🌀 NEW MODES UPDATE", id 2678164256515555941) | **Game modes, a new mode every 12 h** (see [[Cheese Horror — MODES-PLAN|MODES-PLAN.md]]) | minutes/DAU ≥ 12, D1 ≥ 8% |
| 4 | Nov 11–19 | ~Nov 20 | **Chapter 2** (new map; the owner builds the map, I code the logic) or Endless | D7 ≥ 1.5% |
| — | — | Nov 25 | Limited items leave the shop (timer already counts down) | sales spike Nov 23–25 |
