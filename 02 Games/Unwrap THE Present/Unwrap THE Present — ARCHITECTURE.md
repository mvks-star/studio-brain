---
type: source
tags: [snapshot, unwrap-the-present]
status: snapshot
updated: 2026-11-20
source: "r-projects/Unwrap-the-Present/ARCHITECTURE.md"
---
> Снимок `r-projects/Unwrap-the-Present/ARCHITECTURE.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Unwrap THE Present]] · Репозиторий: [[r-projects]]

# Unwrap THE Present! 🎁: technical architecture

> **Status: planned, nothing built yet.** Written 2026-11-04. It follows the Cheese layout:
> - every script is a ModuleScript with `:Init()`, loaded by an `Init` script;
> - tuning lives in `ReplicatedStorage.Configs`;
> - UI uses UIKit + UIMotion;
> - old scripts are archived in `ServerStorage.ScriptBackups`.

## 1. Universe and places

| Place | Role | Server size | Notes |
|---|---|---|---|
| **Lobby** (start place) | Meta: Workshop, cosmetics, Index, pads, leaderboards | 30 | Public servers |
| **Living Room** | Run, Chapter 1, Normal and Hard | 6 | **Reserved servers only**. A direct join is sent to the Lobby |
| North Pole (later) | Run, Chapter 2 | 6 | Same code, different `RunConfig` |

- One universe, so one DataStore, badges and passes for every place.
- `PlacesConfig` maps `game.PlaceId → Role ("Lobby" | "Run")` and `RunId`.

### Shared code between places

- Code shared by every place goes in **Packages** with auto-update on:
  - `ReplicatedStorage.Shared` (configs, UIKit, utilities);
  - `ServerScriptService.Shared` (data, purchases, badges, analytics).
- Role-specific code lives in each place's own folders.
- Rule: **change a shared file in one place, publish the package, then every place updates.**

## 2. What's saved (ProfileStore, universe-wide)

```lua
-- DataService schema, Version 1
{
    Version = 1,
    Gems = 0,
    Workshop = { PaperValue = 0, StartCoins = 0, StartTool = 0, Bag = 0, ElfSpeed = 0, Luck = 0, Speed = 0 },
    Cosmetics = { Owned = { Glove_Default = true }, Equipped = { Glove = "Glove_Default", Effect = "Confetti", Title = nil } },
    Index = {},                       -- [toyId] = count
    Stats = {
        Runs = { Normal = 0, Hard = 0 },        -- started
        Completed = { Normal = 0, Hard = 0 },
        BestTime = { Normal = nil, Hard = nil }, -- seconds
        Layers = 0, Pieces = 0,
    },
    Daily = { Streak = 0, LastClaim = 0 },
    Flags = { TutorialDone = false, GroupRewardClaimed = false },
    Purchases = {},                   -- last 50 receipt ids, so ProcessReceipt grants exactly once
}
```

- **Never saved:** run coins, paper, tool tier, bag, elves and run upgrades. They live only in `RunState` on the run server.
- **Saved during a run:** gems (on each layer clear), Index (on each toy), stats and badges (at the end).
  ProfileStore autosaves, and we also `:Save()` after each layer clear.
- Session locking (ProfileStore) handles the lobby → run teleport: the lobby releases the
  profile on `PlayerRemoving`, and the run place loads it on join.

## 3. Lobby → run → lobby (teleports)

```
Lobby: PartyPadService
  pad countdown ends (or Solo button)
  → code, privateServerId = TeleportService:ReserveServer(RunPlaceId)
  → MemoryStore  "Run:<privateServerId>" = { mode, chapter, party = {userIds}, createdAt }  (TTL 2h)
  → MemoryStore  "ActiveRun:<userId>"   = { placeId, code, expires }                       (TTL 10 min, refreshed by the run)
  → TeleportAsync(RunPlaceId, players, TeleportOptions{ ReservedServerAccessCode = code })
  → on TeleportInitFailed: retry 3× with backoff, then put the players back on the pad

Run: RunStateService
  game.PrivateServerId == "" (a direct public join) → teleport to the Lobby
  read "Run:<game.PrivateServerId>" → mode/chapter (missing in Studio → Normal)
  every 60 s refresh "ActiveRun:<userId>" for players still in the run
  run ends → Results → TeleportAsync(LobbyPlaceId, {player})

Lobby on join: if "ActiveRun:<userId>" exists and the server is alive → "Rejoin your run?" prompt
```

Teleport data from the client is never trusted. The mode comes from MemoryStore, which only the server writes.

## 4. Script tree

```
ReplicatedStorage
  Shared (Package)
    Configs/        PlacesConfig, EconomyConfig, WorkshopConfig, CosmeticsConfig, ToysConfig,
                    ToolsConfig, RunShopConfig, LayersConfig (per chapter/mode), BadgesConfig,
                    MarketplaceConfig (pass/product ids + Scope "Run"|"Profile"), TutorialConfig
    Modules/        UIKit, UIMotion, Remotes (RemoteBank), Signal, Format (1.2K / 3.4M), Rng
  Assets/           ToolModels, Elves, ToyModels, PaperFX, Sounds

ServerScriptService
  Init                         loads Shared, then the folder for this place's role
  Shared (Package)
    DataService                ProfileStore wrapper, schema, migrations, GetProfile/Update
    GemService                 Add/Spend gems, LogEconomyEvent (source/sink)
    PurchaseService            ProcessReceipt router (Profile products here, Run products → RunState)
    PassService                UserOwnsGamePassAsync cache + PromptGamePassPurchaseFinished
    BadgeService               award once, cached
    AnalyticsService           funnel + custom events
    PlaceRouter                ReserveServer / TeleportAsync helpers, retries, MemoryStore keys
  Lobby
    WorkshopService, CosmeticShopService, IndexService, PartyPadService, LeaderboardService,
    DailyRewardService, GroupRewardService, RejoinService, LikeGoalService (later)
  Run
    RunStateService            state machine Waiting → Playing → Finale → Results; player join/leave
    PresentService             builds the active layer as tiles, tile HP, layer clears, shrink anim
    TearService                validates tear requests (rate, distance, tool tier), awards paper
    BagService / SellService   bag capacity, Shredder zone, auto-sell
    RunShopService             tools, bag, speed, elves, team upgrades (coins)
    ElfService                 helper NPCs (no Humanoid: tweened movement, server-side targets)
    ToyDropService             weighted rolls with luck, Index writes
    ResultsService             gems payout, stats, badges, return teleport

StarterPlayerScripts
  Init
  Functionality/  TearClient (input + raycast + local FX), PresentFXClient, ElfVisualClient,
                  SellZoneClient, CameraIntroClient, FinaleCutsceneClient
  UI/             HudClient (coins, bag, LAYER x/12 bar), RunShopClient, ToyPopupClient,
                  ResultsClient, WorkshopClient, CosmeticsClient, IndexClient, PadClient,
                  RejoinPromptClient, TutorialClient, NotificationsClient
```

## 5. The present (how it's built)

- Only the **outermost layer** exists as tiles. Each tile is a 6-face grid of anchored parts,
  ~300–600 per layer. The next layer is one solid inner box, so the scene never holds thousands of parts.
- A tile has `Id`, `HP`, `Material` and `MinTier`. Server state is a table, and the parts are only the view.
- A layer clear destroys the remaining tiles, tweens the present down to the next size and builds the next layer's tiles.
- Paper debris, confetti and pop FX are **client-only** (no network cost).

## 6. Security (server-authoritative)

- The client sends only `Tear(tileId)`. The server checks:
  - the tile exists and is on the active layer;
  - the player is in range (tool range + 4 studs);
  - the player's tool tier ≥ the tile's `MinTier`;
  - the request rate is ≤ the tool's swing rate (per-player timestamp, with small slack).
- Selling is accepted only inside the Shredder zone (server distance check). Coins, gems and bag are server-only.
- Remotes are rate-limited, and purchases are granted only through `ProcessReceipt`.

## 7. Analytics

- **Funnel "Onboarding" (lobby):** Joined lobby → Touched pad → Teleported → Arrived in run.
- **Funnel "Run" (run place):** First tear → First sell → First tool → Layer 1 → Layer 3 → Layer 6 →
  Layer 9 → Finale → Results → Back in lobby → Second run.
- **Economy events:** gems (source: layer / completion / toy / purchase; sink: workshop / cosmetic).
- Badge 1 (Welcome) and badge 5 (Unwrapped!) give the public completion rate, the same
  check we run on rivals.

## 8. Performance budget

| Thing | Budget |
|---|---|
| Present tiles alive | ≤ 600 |
| Elves | ≤ 36 (6 players × 6), no Humanoids |
| Paper debris | client-only, ≤ 150 alive per client, pooled |
| Remote traffic | tear ≤ 10/s per player, batched HUD updates ≤ 4/s |
| Mobile | UI tested at phone size, tap-and-hold to tear |
