---
type: source
tags: [snapshot, catch-the-artist]
status: snapshot
updated: 2026-11-20
source: "r-projects/Catch-the-Artist/ARCHITECTURE.md"
---
> Снимок `r-projects/Catch-the-Artist/ARCHITECTURE.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Catch the Artist]] · Репозиторий: [[r-projects]]

# Catch the Artist! — architecture

Read from Studio on **2026-11-18**: lobby place **129928276175025** (Studio version 2170, live 2150) and
match place **128116595643194** "Game" (Studio version 553, live 546). Studio has unpublished edits in both,
so the live build can differ from what's described here. Not play-tested.

## 1. The two places

```
             Roblox join
                 │
                 ▼
 ┌──────────────────────────────────┐   TeleportAsync(128116595643194, players,
 │ LOBBY  129928276175025 (root)    │   ShouldReserveServer = true,
 │ 50 players/server (universe)     │   TeleportData {expectedCount, expectedUserIds})
 │ one pad: Workspace.Teleport      │ ─────────────────────────────────────────────┐
 │ 3–12 players, 20 s timer         │                                               ▼
 └──────────────────────────────────┘                     ┌──────────────────────────────────┐
                 ▲                                        │ MATCH "Game" 128116595643194     │
                 │  client TeleportService:Teleport(      │ reserved server, one match only  │
                 │  129928276175025) on the "Return"      │ map + speed vote → up to N       │
                 └────────────── button ───────────────── │ draw/vote stages → end screen    │
                                                          └──────────────────────────────────┘
```

- A match server runs **one match** and then stops (`RoundSystem:Init` breaks its loop after the first
  `StartRound`). Players go back with the **Return** button on the end screen (`GameStateManager:SetupButtons`),
  which sends them to a random lobby server, not the one they came from. Every match costs two loading screens.
- **Shared save:** both places use `ProfileStore` with store `ProjectData_v1`, key = UserId
  (`PlayerController`, `DATA_VERSION = "v1"`). The session lock moves with the player on teleport.
- Code is **copied** between places, not shared: only TopbarPlus is a Package. The configs have drifted (§6).

### Save data (`PlayerController.DataTemplate`, match copy)

`Cash` (starts 500) · `Imposter` (times picked) · `InnocentWins` · `ImposterWins` · `BaseImposterChance` (5) ·
`ImposterTickets` · `Rounds` · `Playtime` · `Tutorial` · `SocialReward` · `Inventory {Chairs, Pens, Titles, Animations}` ·
`Equipped {Chair, Pen, Title, Animation}` · `Gifts` · `Obby {ObbyClaimed, Wins}` · `DailyReward {CurrentDay, LastClaimed}` ·
`Quests {Daily, Weekly}`. Also written at runtime: `FunnelRounds`, Wisp data (WispPack).

## 2. Boot

Both places, server and client, use the same loader:

```lua
-- ServerScriptService.Initialize / StarterPlayerScripts.Initialize
for _, child in ipairs(ModulesFolder:GetChildren()) do
    local ok, Module = pcall(require, child)
    if ok then Module:Init() else warn(...) end   -- Init() is NOT inside pcall
end
```

Only `require` is protected. If any module's `Init()` throws, the loop stops and **every module after it
(in `GetChildren` order) never starts** — e.g. MarketplaceController (purchases) or QuestsManager.
The client loader loads `UI/` first, then `Game/`.

## 3. Lobby place (129928276175025)

**Server** (`ServerScriptService.Modules`, all started by `Initialize`):

| Module | Job |
|---|---|
| `PlayerController` | ProfileStore load/save, Cash (`AddCash` with multipliers), passes cache, gifts, leaderstats |
| `LobbyService` | imposter-chance display, cosmetics shop buy/equip, titles, pen on the back, chair skins |
| `MatchmakingManager` | the `Teleport` pad queue: min 3 / max 12, 20 s timer (5 s when full), invite prompt (+100 Cash), "buy imposter" prompt, `TeleportAsync` to the match |
| `QuestsManager` | 3 daily + 3 weekly quests (seeded by day/week), progress, claim, playtime quest |
| `DailyRewardsManager` | daily login reward streak (not read in detail) |
| `RewardsManager` | other rewards (not read in detail) |
| `MarketplaceController` | `ProcessReceipt`, passes, gifts |
| `LeaderboardManager` | Rounds leaderboard + top-3 rigs |
| `ObbyManager`, `PracticeSystem` | lobby obby, practice canvas |
| `AdminController`, `ReportController` | admin tools, drawing reports |
| `FunnelTracker` | AnalyticsService funnels (§7) |

Other server scripts: `AFKHandler`, `PlayerCollisions`, `ColletionService` (tag handlers), `WispPackProductsServer`
(WispPack: Wisps, eggs, limited stands, Archangel cutscene — `ServerStorage.WispPack`).

**Client** (`StarterPlayerScripts`): `Game/` MatchmakingClient, OnboardingClient, PromptManager, TopbarManager,
NotifyManager, AdminClient · `UI/` HUDButtons, ShopHandler, InventoryManager (+VisualItemsManager),
QuestsHandler, RewardsManager, PracticeManager, SocialManager, UIEffects · AFKClient, WispStandButtons,
WispPackProductsClient, ScrollCanvasFit.

**World:** one teleport pad (`Workspace.Teleport`, tag `Teleport`), Rounds leaderboard, old Innocent/Obby
leaderboards under `Workspace.Oldmap`, shop rig, like counter, AFK/levitate zones.

## 4. Match place (128116595643194)

**Server** (`ServerScriptService.Modules`):

| Module | Job |
|---|---|
| `RoundSystem` (1,384 lines) | the whole match: wait for teleported players, roles, stages, voting, end, rewards; also handlers for paid effects |
| `RoundSystem.ChairManager` | seats/canvases, teleport to chairs, pens, elimination highlights/shake, chair skins |
| `RoundSystem.RoundAbilities` | imposter abilities Peek / Freeze / Spill (+ Swap) with cooldowns (Wisp perks shorten them) |
| `RoundSystem.RoundShop` | in-match cosmetics buy/equip |
| `MapManager` | 15 s **map vote** (3 random of 7 maps) + **speed vote** (Fast 45 s / Normal 60 s / Slow 90 s draw) |
| `PlayerController`, `QuestsManager`, `FunnelTracker` | copies of the lobby modules (with drift) |
| `MarketplaceController` | `ProcessReceipt` for match products (§5) |
| `TitleManager` | titles, pen on the back |
| `AdminController`, `ReportController` (774 lines) | admin, reports with drawing images |

`WispPackServer` moves `ServerStorage.WispPack` to ReplicatedStorage and starts `WispEquipService`,
`WispMatchPerks` (cheat death, free abilities, jumpscare) and `MatchShopService` (Angel Save, spectator trolls,
Emergency Meeting, Spotlight, Disco). `AFKHandler` is **disabled** here.

**Client:** `Game/` GameStateManager (700, HUD + end screen + Return), VoteManager (+ReactionHelper, ReportHelper),
SpectateManager, MapClient, ThemeHandler, OnboardingClient (592), ChatManager, NotifyManager, TopbarManager ·
`UI/` CanvasManager (1,149, the drawing tool), AbilitiesManager, HUDButtons, AdminClient, UIEffects.

**Maps** (`MapConfig` → `ReplicatedStorage.Assets.Maps`): Baseplate, Forest, Ice Forest, Plot, Volcano, Beach, Cloud.
**Themes** (`ThemeConfig`): categories (ANIMALS, FOOD, …) of prompts like "Pet", "Dessert"; one random prompt per stage
unless someone bought **Choose Next Theme**.

### Match flow (`RoundSystem`)

| Step | Time | Code |
|---|---|---|
| Wait for the teleported group | until `expectedCount` joined, or 30 s and ≥ 2 | `WaitForTeleportedPlayers` |
| Map + speed vote | 15 s | `MapManager:StartMapVote` |
| Intermission | 5 s (`IntermissionTime`) | `RunIntermission` |
| Roles | — | `AssignRoles`: ticket holders first, then weighted by `BaseImposterChance` (×2 with pass, ÷3 if imposter last match); 2 imposters at **≥ 8** players |
| "Game is starting" | 5 s | `StartRound` |
| **Stage loop** (until an end condition) | | |
| · theme reveal (paid theme pick waits up to 30 s) | 8 s | |
| · draw | 45 / 60 / 90 s (15 in Studio); ends early if everyone pressed Done; paid +30 s | `WaitDrawingPhase` |
| · collect canvases | ≤ 10 s | server pulls each canvas with `GetLiveCanvas:InvokeClient`, 6 in parallel, splits into 24 KB chunks; clients fetch with `GetDrawingChunk` |
| · vote | 20 s + 3 s per alive player | `RunVotingPhase`; tie or 0 votes = nobody out |
| · ejection (reveal, emote, shake) | ~8–12 s | Archangel Wisp / Angel Save can cancel it |
| · wrap-up | 3 + 2 s | |
| End | 5 s final-table camera | `CheckGameEndConditions`: no imposters → innocents win; innocents ≤ imposters → imposters win |

A typical 8–10-player Normal-speed match is roughly **6–9 minutes** of match time, plus the lobby queue and two teleports.

**Rewards** (match `RoundConfig.Rewards`, before multipliers): innocents win 250 · imposter win 500 · losing side
100 · voting out an imposter 50 · per stage survived 50 · +1 Round. `PlayerController:CalculateTotalMultiplier`
applies the passes and a friends bonus (max +20%, `MAX_FRIEND_BONUS`).

## 5. Monetization map

| Where | Product | Handled in |
|---|---|---|
| both | Passes: VIP 1918233068, 2× Cash 1919271089, 2× Imposter 1919115058, Color Wheel 1918996169 | `PlayerController` pass cache, `MarketplaceController` |
| lobby | Gift versions of the 4 passes, 5 Cash packs, Next Imposter ticket, Starter/Epic/Ultra packs, Claim-all daily, Claim-all quests, special offers, cosmetic item products | lobby `MarketplaceController` |
| match | Cash packs (same ids, **different amounts**), Next Imposter, Choose Next Theme, Double Reward, Reveal Imposters, Reveal Theme, Swap Drawings, Kill All Imposters, Kill All Innocents, Nuke All Drawings, Add 30 s, Become Imposter, Erase Drawing (spectator), item products | match `MarketplaceController` |
| match (WispPack) | Angel Save 199, Emergency Meeting 45, Spotlight 15, Disco 15, spectator trolls (Tomato 5, Haunt 9, Ink Blot 25, Cheer 5) | `MatchShopService.HandleReceipt` |
| lobby (WispPack) | Wisp slots 299 / 599, eggs, limited stands (Jack-o-Wisp 666, Archangel 888, Super Evil Pen 299) | WispPack services |

Whether the WispPack products are in the live build (546/2150) is not confirmed.

## 5b. After the P0 fix (Studio, 2026-11-18, not published yet)

Sections 6–8 below describe the state **before** the fix. What changed (details in [[Catch the Artist — P0-FIXES-2026-11-18|P0-FIXES-2026-11-18.md]]):

- `ReplicatedStorage.Modules.Configs` is identical in both places (meant to become one Package):
  ProductsConfig (with `Where` = Lobby / Match / Both), ItemConfig, RoundConfig (+ `Queue`, `Imposter`),
  QuestsConfig, ThemeConfig, MapConfig, **ImposterOdds** (exact chance), `_README`.
- Purchases: `MarketplaceController` per place with handler lists; profile keeps `PurchaseIds` (never twice) and
  `ProductCredits`. Match products go through `RemoteBank.RequestProduct` → `MarketplaceController.ProductRules`
  (CanUse / Apply) → server-side prompt.
- Loader: `Initialize` skips a failing module (`workspace.FailedModules`).
- Chance: lobby `MatchmakingManager.UpdateChances` (only writer; exact on pad, `~` off pad); match
  `RoundSystem:RecalculateDisplayChances` (on profile load, frozen after roles).
- Analytics: identical `FunnelTracker` in both places; session id in TeleportData; MatchLoop + Onboarding funnels;
  custom events; economy events from `PlayerController:AddCash(…, reason, type)`.
- RemoteBanks cleaned (lobby −27, match −18, `RequestProduct` added); `SetAFK` handled in the lobby;
  `ExecuteSwap` needs a paid token; spectating only for players out of the round.

## 6. Drift between the two places (same file name, different content)

| Config | Lobby | Match | Effect |
|---|---|---|---|
| `ProductsConfig.CashAmounts` (same 5 product ids) | 2,500 · 12,500 · 40,000 · 125,000 · 450,000 | 1,000 · 5,000 · 15,000 · 40,000 · 100,000 | same Robux, 2.5–4.5× less Cash if bought in a match |
| `ProductsConfig.ProductToItem` | 3612445485 = Office Chair, 3612445449 = Banana … | 3612445485 = Tree Stump, 3612445449 = Crate … | the same product grants a different chair depending on the place |
| `RoundConfig` | DrawTime 10, Intermission 15, wins 500/1000, 2 imposters at ≥ 8 | DrawTime 45/60/90, Intermission 5, wins 250/500, 2 imposters at ≥ 8 | the lobby copy is stale; lobby UI shows the wrong numbers if it reads it |
| `MatchmakingManager.getImposterCount` | 2 imposters at **≥ 7** | — | queue shows a wrong imposter % at 7 players |
| `BaseImposterChance` default | 5 (matchmaking) / 10 (LobbyService) | 10 (`AssignRoles`) / template 5 | small display errors |
| `ItemConfig`, `ThemeConfig` | 10,358 / 2,061 chars | 10,207 / 3,109 chars | not compared line by line |

## 7. Analytics in code

Only `AnalyticsService:LogFunnelStepEvent` through `FunnelTracker`. **No** `LogEconomyEvent`, `LogCustomEvent`
or `LogOnboardingFunnelStepEvent` in either place.

| Funnel | Step 1 logged | Later steps logged | Problem |
|---|---|---|---|
| `SessionTime` | lobby join (twice: `FunnelTracker:Init` and `QuestsManager`) | 2/5/10/15/20/30 min, per server | resets on every teleport, so it measures one server visit |
| `RoundsProgression` | every lobby join (new GUID per server) | in the match, from the **lifetime** `FunnelRounds` counter (first 3 rounds ever) | steps belong to different session ids and different people; the 51% in snapshot 1 doesn't mean "half of visits never play" |
| `InnerRoundPhases` | each stage's vote, id = `Round_<time>_<userId>` | stages 2, 3 | can't tell "match ended" from "player left" |
| `Quests` | on any quest sync (`sendQuestsToPlayer`), not on opening the menu | completed / claimed 1–3 | step 1 label is wrong |
| `Purchasing` | never ("Base Chair") | 1st / 2nd Cash purchase | funnel has no step 1 |

## 8. Remotes

All in `ReplicatedStorage.RemoteBank` (TypedRemote). Match: ~85 events/functions — round state (`SyncState`,
`ShowRole`, `StartDrawingPhase`, `StartVotingPhase`, `PlayerVoted`, `VotingResult`, `EndGameResult`…), drawing
transport (`GetLiveCanvas`, `GetDrawingChunk`, `BroadcastDrawings`), abilities, map/speed vote, spectate,
reactions, reports, admin. Server checks: canvas ≤ 6 MB, theme ≤ 40 chars, vote 0.5 s cooldown, role checks on abilities.
`SetGiftIntent` takes the target, product and **pass id from the client** without checking them (see TODO P0.5).
