---
type: source
tags: [snapshot, roblox-starter-kit]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/SKILL.md"
---
> Снимок `rstudio-skills/roblox-starter-kit/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-starter-kit
description: Roblox game starter kit - config-driven core systems to start any new game at 60-70% done - saving (ProfileStore + Replica, never wipes, migrations), currencies and a server-checked shop, Robux products and gamepasses without lost or double grants, daily reward (streak never resets), playtime gifts, codes, analytics, friend bonus and a mobile-first UIKit HUD. Use whenever the user starts a new Roblox game, asks for data saving, an economy, a shop, dev products, gamepasses, daily rewards, playtime rewards or codes, or wants to install the starter kit into a place.
---

# Roblox Starter Kit (v0)

> **Shared rules (every skill).**
> 1. Priority: the owner's reference → the owner's words → the game's theme → kit defaults.
> 2. No uploads to Roblox (`claude-setup/NO-UPLOADS.md`): prepare files, the owner uploads. Never use usage credits.
> 3. Never write API keys or tokens to files or chat.
> 4. Studio MCP tools: `claude-setup/TOOLS.md`.
> 5. Owner's code style: no comments (or one line), `warn()` on errors, `print()` only for debugging, whole files.

A new game changes only its core loop, theme and `Config`. Sources come from the owner's games
(Cheese Horror structure + Catch the Artist purchase safety). Spec and decisions: vault
`studio-brain/04 Workflow/Starter Kit.md`.

> **Lessons rule:** read this skill's lessons / "Частые ошибки" before a job; add new lessons right after (`claude-setup/LEARNING.md`).

## Files → place
| File | Place | Type |
|---|---|---|
| `kit/ReplicatedStorage/Kit/Config.luau` | `ReplicatedStorage.Kit.Config` | ModuleScript |
| `kit/ReplicatedStorage/Kit/Format.luau` | `ReplicatedStorage.Kit.Format` | ModuleScript |
| `kit/ReplicatedStorage/Kit/RemoteBank/init.luau` + `TypedRemote.luau` | `ReplicatedStorage.Kit.RemoteBank` (+ child `TypedRemote`) | ModuleScript |
| `kit/ServerScriptService/Kit/Boot.server.luau` | `ServerScriptService.Kit.Boot` | Script |
| `kit/ServerScriptService/Kit/Services/*.luau` | `ServerScriptService.Kit.Services.<Name>` | ModuleScript |
| `kit/ServerScriptService/Kit/Services/Codes/init.luau` + `CodesConfig.luau` | `...Services.Codes` (+ child `CodesConfig`) | ModuleScript |
| `kit/StarterPlayerScripts/Kit/Boot.client.luau` | `StarterPlayer.StarterPlayerScripts.Kit.Boot` | LocalScript |
| `kit/StarterPlayerScripts/Kit/Modules/*.luau` | `...StarterPlayerScripts.Kit.Modules.<Name>` | ModuleScript |

Libraries (not in this folder, install once per place):
- `ServerStorage.ProfileStore` — loleris ProfileStore. Server only, never in ReplicatedStorage/First.
- `ServerScriptService.ReplicaServer`, `ReplicatedStorage.ReplicaClient`, `ReplicatedStorage.ReplicaShared` — MadStudio Replica.
- `ReplicatedStorage.Modules.UIKit` — from `roblox-ui-designer/kit/UIKit.luau` (HUD only).

Install sources with `ScriptEditorService:UpdateSourceAsync`. Removal = delete the three `Kit` folders.
Turn on Studio API access (Game Settings → Security) to test saving in Studio.

## Boot order (why purchases are never lost)
`Boot` requires every module, then calls `:Init()` on all of them **one by one**, then `:Start()`
on all of them. Server order: Analytics, DataService, Economy, Marketplace, Shop, Daily, Playtime,
Codes, then any other module in `Services`, then modules in `ServerScriptService.Game` (A–Z).
Client: PlayerData, Hud, then `PlayerScripts.Game`.
- `Init`: no yielding, no players — register products, read config.
- `Start`: connect players and remotes. `ProcessReceipt` is set in `Marketplace:Start`, after every
  `Init`, so no product arrives before its handler exists.

Game code goes in `ServerScriptService.Game` / `StarterPlayerScripts.Game` as modules with `Init`/`Start`.

## Config (`ReplicatedStorage.Kit.Config`)
| Field | Meaning |
|---|---|
| `DataStore` | DataStore name. Change the suffix only to start everyone fresh on purpose. |
| `Currencies` / `CurrencyOrder` | `Id = { Name, Icon, Start, Color }`, order for HUD and text. |
| `Leaderstats` | Currency ids or root `Data` fields shown on the player list. |
| `Data` | Game fields added to the profile (`Wins = 0`). Must not clash with kit fields. |
| `FriendBonus` | `PerFriend`, `Max`: multiplier for `Economy:Add(..., useBonus = true)`. |
| `Admin` | `UserIds`, `GroupId`, `MinRank`, `StudioAdmins`, `Iris` (path), `Key`, `Command`, `LogSize` — see Admin panel. |
| `HudButtons` | HUD tiles in order: any of "Shop", "Daily", "Gifts", "Codes", "Social" (Social = kit "Free Rewards" window). Missing = no tile, no window. |
| `RoundsConfig` (own file) | rounds: phases, players, maps/modes selection, rewards, late join — see Rounds. |
| `Shop` | `ItemId = { Name, Currency, Price, Icon, Order }` — bought with currency, owned forever. |
| `Migrations` | `OldId = "NewId"` (rename) or `OldId = { Coins = 250 }` (refund). Applied on load. |
| `Gamepasses` | `Key = { id, id2 }` — several ids give the same pass. `0` = not created yet. |
| `Products` | `Key = { Id, Name, Reward = { Coins = 500 } }` or `Donation = true`. `Id = 0` = "SOON". |
| `Daily.Days` | Rewards per day; loops after the last day; a missed day never resets the streak (UTC days). |
| `Playtime` | `{ Id, Time (s), Reward }` per session. |

Reward table everywhere: `{ Coins = 50, Gems = 2, Item = "Sword" }` (any currency id + optional `Item`).
Codes live server-only in `Services.Codes.CodesConfig`: `CODE = { Coins = 100, Expires = "2026-12-31" }`.

## Server API (require from `script.Parent` or `ServerScriptService.Kit.Services`)
- `DataService:Get(player, path, fallback)`, `:Set(player, path, value)`, `:Increment(player, path, n)`,
  `:Insert` / `:Remove` (arrays), `:WaitForProfile(player, timeout)`, `:IsLoaded`, `:Save`,
  `:GetPlaytime`, `:OnProfileLoaded(fn(player, profile))`, `:OnBeforeRelease(fn(player, profile))`.
  `path` = `"Wins"` or `{ "Currencies", "Coins" }`. **Always change data through `Set`** — it
  updates the save, the client (Replica) and leaderstats in one call. Writing `profile.Data` directly
  does not reach the client.
- `Economy:Get / Add(player, currency, amount, transactionType?, sku?, useBonus?) / Spend / Owns /
  GiveItem / Grant(player, reward, transactionType?, sku?) / GetMultiplier`. Every change is logged
  to AnalyticsService economy events.
- `Marketplace:RegisterProduct(key, fn(player, receipt) -> boolean)` (in `Init`), `:PromptProduct`,
  `:Owns(player, passKey)`, `:PromptGamepass`, `:OnGamepassChanged(fn(player, key, owned))`.
- `Shop:Buy(player, itemId)`, `Daily:Claim`, `Playtime:Claim`, `Codes:Redeem` — also reachable by
  the client through `RemoteBank` (`BuyItem`, `ClaimDaily`, `ClaimPlaytime`, `RedeemCode`), each
  returning `{ Success, Message }`.
- `Analytics:Funnel / FunnelOnce / ResetFunnel / Onboarding / Custom / Economy`.

## Settings, SFX, UIShine, Tutorial, Windows (v1)
Config: `Settings` (toggles `{ Id, Name, Default }`, saved in `Data.Settings`), `SettingsWindow`
(frame name), `Sounds` (`Name = { Id, Volume }`, empty Id = silent), `Music` (playlist), `Combo`,
`Shine` + `ShinePresets` (Soft / Sharp / Double), `Tutorial` (`UiFolder`, `AssetsFolder`, `Steps`, `Reward`).
- **Windows**: any GuiButton with attribute `OpenWindow = "FrameName"` toggles that frame (one open
  at a time, small pop). A button named `CloseBtn` closes the window it sits in. `Windows:Open/Close/
  Toggle/IsOpen/Get`, `Windows.Changed(name, open)`.
- **Settings**: fills the game's settings frame from its `ScrollingFrame.ToggleTemplate`
  (`SettingName`, `OnBtn`/`OffBtn`), hides the other demo rows. Built-ins: `Music`, `Sounds` mute the
  `Music`/`SFX` SoundGroups; `Shine` hides shines. `Settings:Get/Set/OnChanged`. Server validates (bool only).
- **Sfx**: `Sfx:Play(name, pitch?)`, `Sfx:Combo(name)` (+1 semitone per call inside `Combo.Window`,
  capped at `Combo.Max`), click sound on every GuiButton (attribute `NoClick` to skip), coin combo
  on every currency gain. Sounds go through `SoundService.SFX` / `Music` groups.
- **UIShine**: tag a GuiObject `Shine` (attributes `ShinePreset`, `ShineAngle`, `ShineWidth`,
  `ShineTransparency`, `ShineLoopDuration`, `ShineDelay`, `ShineColor`) or call `UIShine.Apply(obj, opts)`.
  A white frame with a moving UIGradient band; copies the target's UICorner. Replaces the UIKit shine.
- **Tutorial**: step index lives in `Data.Tutorial` (resumes after rejoin); the server moves it only
  forward, one step at a time, and checks `Zone` steps by distance. Step types: `Text` (Duration),
  `Button` (GuiObject with attribute `TutorialTarget = Target`), `Window` (frame opened), `Zone`
  (`workspace.<Part>`, Radius). Visuals reuse the owner's TutorialSystem UI (Information typewriter,
  Highlight, Arrow) and assets (TutorialBeam, Arrow mesh) when `UiFolder`/`AssetsFolder` exist, with
  simple fallbacks otherwise. Reward granted once at the end; each step logs an onboarding funnel step.

## Spin wheel
- Spins are a currency (`Config.Currencies.Spins`, `Start = 1` = first spin free), so products,
  codes, daily days and rewards can give `{ Spins = 3 }`. Packs: `Config.Products.Spins3/Spins9`.
- One free spin every `Config.Spin.FreeEvery` seconds (`Data.Spin.NextFree`, checked on join and
  every 15 s; offline time gives at most one).
- Server picks the slice by `Weight`, spends 1 spin and grants the reward in the same call
  (`RemoteBank.Spin` → `{ Success, Index, Message }`). Never let the client "claim" a reward.
- Client fills the game's wheel frame by names in `Config.Spin` (`Window`, `Wheel` with slices named
  `1..N` holding `Amount` / `Percentage` / `Icon`, `Arrow`, `Dim`, `SpinButton` with `Title` / `Info`,
  `Products` = button path → product key). Animation: quint spin to the server's slice, tick SFX
  and arrow wobble per slice, FOV punch, dim. `RewardScreen` (optional module in PlayerGui with
  `.Show({ icon, display })`) or a notification after 2 s. GuiObjects with attribute
  `BadgeFor = "Spins"` show while the player has spins. Keep slice names short (they are small).

## Buttons from bought UI packs
Many packs set `Active = false` on buttons: then `Activated` never fires. Kit code binds through
`Path.OnPress(button, fn)` (Activated, or MouseButton1Click when not Active). Use it for any button
the kit did not create.

## Client API
- `PlayerData:Get(path, fallback)`, `:Watch(path, fn(value))` (fires now and on every change of that
  path or anything inside it), `:Wait()`, `:IsReady()`.
- `Hud:Notify(text, color?)`, `Hud:Open(windowName)`.

## Purchase safety (do not remove)
- Receipt: wait for the profile (15 s) → skip if `PurchaseId` is already in `Data.PurchaseIds` →
  run the handler → store the id (last 100) → `profile:Save()` → `PurchaseGranted`.
- Unknown product, handler error, `false`, or no profile → `NotProcessedYet` (Roblox retries).
  Never treat an unknown product as a donation.
- Gamepass ownership is cached in `Data.Passes` and refreshed on every join.

## Data rules
- A load failure kicks the player; it never resets the profile. A session stolen by another server
  kicks the player too.
- Unknown item ids stay in the profile; the client only shows ids that exist in `Config.Shop`.
- Playtime is committed every 30 s and on leave; `BindToClose` waits up to 25 s.

## Testing in Studio
- `execute_luau` in the Server datamodel runs in its own VM: `require(Services.X)` there returns a
  fresh copy, not the running service (and re-running ReplicaServer duplicates its remotes). Put a
  test module with `Start()` in `ServerScriptService.Game` (and `StarterPlayerScripts.Game` for the
  client), print results, read `get_console_output`, then delete the test modules.
- With Studio API access on, ProfileStore writes to the place's real DataStore (`Config.DataStore`).
- Replica `Subscribe` ignores players who have not called `RequestData` yet; DataService waits for
  `ReplicaServer.NewReadyPlayer` — keep that.

## Performance and exploits (before release)
Untested yet — read `reference/performance.md`: unreachable/decor parts get `CanCollide/CanTouch/CanQuery = false`,
simple collisions, no shadows on small props, merge static parts, measure before/after; Lag Hunt audit
with one cheap agent (scripts → parts → effects → sounds+UI, worst first); server-side remote checks.

## Leaderboards (untested, 2026-11-24)
`Services/Leaderboard.luau`, ported from Cheese Horror's `LeaderboardManager` (proven in a live game).
- `Config.Leaderboards.Boards`: `Stat = { Path, Format = "Number"|"Commas"|"Clock"|"Short", Ascending?, Prefix?, Suffix? }`.
  `Path` is a `DataService` path (`"Wins"`, `{ "Currencies", "Coins" }`); `"Playtime"` uses `DataService:GetPlaytime`
  (live, with the current session). One OrderedDataStore per stat: `<DataStore>_LB_<Version>_<Stat>`.
- Boards: models in `workspace.Leaderboards` with attribute `Stat` (or the stat name in the model name),
  `PrimaryPart.SurfaceGui.Leaderboard.ScrollingFrame` with rows `1..N` (`UsernameStat`, `AmountStat`, `PlayerProfile`),
  optional `Rigs.Top1..Top3` (dressed as the top players, looping animations from `RigAnimations`).
- Writes changed values every `WriteEvery` s and on leave (`OnBeforeRelease`); refreshes boards every `RefreshEvery` s.
  Zero values are never written.
- Board model template: `assets/LeaderboardBoard.rbxm` (Cheese Horror board, exported 2026-11-24). Cheese styling — reuse the SurfaceGui structure and the rigs, restyle per game.

## Rig (R15 first, R6 fallback) — tested 2026-11-25
`ReplicatedStorage/Kit/Rig.luau`. Use it whenever code touches body parts or joints, so the same code works on R15 and R6.
- `Rig.Kind(char)` → "R15" / "R6".
- `Rig.Find(char, name)` / `Rig.Wait(char, name, timeout)` — any R6 or R15 name ("Right Arm", "RightHand", "Torso") → the matching part on this rig.
- `Rig.Motor(char, "RootJoint" | "Neck" | "Waist" | "RightShoulder" | "LeftShoulder" | "RightHip" | "LeftHip")`.
- **New Roblox joints (Avatar Joint Upgrade):** R15 players may get `AnimationConstraint` instead of `Motor6D`; setting `C0` on them errors. `Rig.Motor` returns a wrapper whose `C0`/`C1` map to `Attachment0`/`Attachment1`, so `joint.C0 = ...` code keeps working. Never check `IsA("Motor6D")` alone — use `Rig.IsJoint`.
- Missing part/joint → one `warn`, returns nil, nothing breaks.
- Tested in Play on R6 and R15 (new joints) with SKATER systems (Run, Wall Run, Swim, Flight, Flashlight, Hoverboard).

## Quests (frame = Catch the Artist, owner 29.11) — not tested yet
- The window is the **Catch the Artist quest frame** (Bespoke UI kit, bought officially by the CTA owner; allowed in our games).
  `kit/StarterGui/build_quests_frame.luau` rebuilds it 1:1 as `StarterGui.Quests.QuestsFrame` (Header + timers,
  DAILY/WEEKLY tabs with Warning badges, `DailyQuests`/`WeeklyQuests` lists with a `Template` row, `ClaimAll` =
  "Instantly Complete All Quests?" Robux bar) + optional UIKit `Open` tile. Never invent another quest window.
- Options in `Kit/QuestsConfig`:
  - `Sets.<Set>.Count` — quests per tab, default **3** (fits the frame as is).
  - `Window.Scroll = true` → lists become ScrollingFrames (5+ quests); rebuild the frame after changing it.
    `Window.VisibleRows` = rows visible without scrolling (3). Too many rows without Scroll → warn at start.
  - `Sets.<Set>.Bonus = { Text, Reward }` (off by default, example in `BonusExample`) → bonus quest pinned first
    (LayoutOrder -1, gold row) in that tab; done when every quest of the tab is claimed.
  - `SkipProduct = "QuestsSkip"` (`Config.Products.QuestsSkip.Id`) → Robux "complete all"; Id 0 hides the bar.
  - `RewardPrefix` — text on the claim button ("$250").
- Claim button: grey + reward while in progress, green + pulsing Warning when ready, "Claimed" after.
- Future (not now, only for an update): quest **tracking** like Tower Defense Simulator (vault
  `03 References/TDS UI Reference (2026-11-24).md`) — a small HUD list of quests the player follows / can do now.

## Social rewards (one modular system, owner 28.11) — tested 30.11 (group claim, state, window binding)
- Files: `Kit/SocialConfig` (actions + rewards), server `Services/Social`, client `Modules/Social`, remote `Social`.
  Turn actions on/off in `SocialConfig.Actions`; nothing else changes per game.
- Actions and how they are checked:
  - `Group` (`GroupId`): server checks `GroupService:GetGroupsAsync` (fresh web call; `IsInGroup` is cached per
    session). Members get the player attribute `InGroup` (chat tag, doors, bonus). Client prompt = `GroupService:PromptJoinAsync` (checked 1.12), skipped when `InGroup` is already true (for members it never returns).
  - `Notifications`: `ExperienceNotificationService` opt-in prompt; the server cannot check it, so one time only.
  - `Event` (`EventId`): `SocialService:PromptRsvpToEventAsync` → Going; one reward per EventId (new event = new reward).
  - `Invite`: `PromptGameInvite`; reward per invited friend, `InvitesPerDay` cap (client reports the count).
  - `Referral`: a NEW player (playtime ≤ `NewPlayerMaxPlaytime`) joining with `GetJoinData().ReferredByPlayerId`
    → both get rewards; inviter offline → reward waits in DataStore `SocialPending_v1`, given on next join.
  - Like / favourite: no Roblox API can check it → use like-goal **codes** (Kit Codes), never "click to claim".
- Optional window `SocialRewards`: buttons named after action ids, each with a `Reward` label and a `Done` mark.
  The window itself is built from a reference (CTA social UI or a bought pack), not invented. Game code: `Social:Prompt(id)`.

## Admin panel (Iris, owner 28.11) — tested 1.12 (server commands + Iris window builds every widget)
- Files: server `Services/Admin`, client `Modules/Admin`, remote `Admin`, `Config.Admin`. Needs **Iris** in the place
  (`ReplicatedStorage.Modules.Iris`, path in `Config.Admin.Iris`; owner's copy `D:\Studio\AssetsZIP\Assets\Modules\Iris.rbxm`,
  not the one inside SmartBone; the owner inserts it, Claude cannot insert local files). Checked 1.12: no network code.
  No Iris → one warn, panel off, the rest of the kit works. Uses `Window`, `CollapsingHeader`, `Tree`, `InputNum`,
  `InputText`, `Checkbox`, `ComboArray`, `SetNextWidgetID`. Studio MCP mouse clicks do not reach Iris (it reads the
  real mouse), so clicks are tested by hand.
- Who is admin (server decides, by UserId, never by name): `UserIds`, group rank ≥ `MinRank` (`GroupId`, or the
  owning group), the place creator, everyone in Studio (`StudioAdmins`). Admins get attribute `KitAdmin`; only they load Iris.
- Open: `F2` (`Key`) or chat `/admin` (`Command`). Every command is checked again on the server, logged (last `LogSize`,
  shown in the panel) and sent to Analytics as `Admin_<id>`.
- Built-in commands: give / set currency, give item, **server boost** (x currency for N minutes: `workspace` attribute
  `ServerBoost`, used by `Economy:GetMultiplier` for `useBonus` gains; this is the hook for admin-abuse events),
  announce (filtered by TextService), kick, bring, go to, walk speed, heal, respawn, show currencies, reset daily,
  restart tutorial, complete quests, reset social rewards. Target "All" = everyone.
- Game commands: `Admin:Register(id, { Category, Name, Args = { { Name, Type = "Player"|"Number"|"String"|"Bool"|"Currency"|"Item"|"Choice", Default, Min, Max, Options } }, Run = function(admin, args) return "message" end })`
  from a game module (Init or Start). `args.Target` is a list of players. The panel builds the inputs by type.

## Rounds (own modular system, owner 1.12) — tested 1.12 solo + Studio local server with 3 players
Catch the Artist rounds are NOT used (owner: badly made; one match per server, 1,384-line file, config drift). Plan: vault `04 Workflow/Rounds System Plan.md`.
- Files: `Kit/RoundsConfig`, server `Services/Rounds` (`init` = phases, `Round` = one round's state, `Teams`, `Maps`, `Results`, `Modes/`), client `Modules/Rounds`, remotes `Rounds` + `RoundResult`.
- Phases on one server, forever: Waiting (`MinPlayers`, Studio `StudioMinPlayers`, AFK excluded) → Intermission (map/mode vote) → Starting (spawn, freeze) → Playing → Ending (results, rewards) → Cleanup (map + tracked things removed even after errors, players respawn in the lobby).
  State = attributes on `ReplicatedStorage.RoundState` (`Phase`, `EndsAt` server time, `RoundId`, `Map`, `Mode`, `<Map|Mode>Options/Votes/Labels`);
  players get `InRound`, `RoundAlive`, `RoundTeam`, `RoundRole`, `RoundScore`.
- Maps: Models in `ServerStorage.Maps`; spawns = parts named `Spawn` or tagged `RoundSpawn` (attribute `Team` for team spawns). `MapSelect`/`ModeSelect` = `Vote` | `Rotation` | `Random`.
- A game adds a **mode** module in `ServerScriptService.Game.Modes` (kit examples in `Rounds/Modes`) and lists it in `RoundsConfig.Modes`:
  `{ Name, Teams = { Kind = "FFA" | "Teams" (Names) | "Roles" (Roles = { { Name, Count = n or { [minPlayers] = n } }, { Name, Rest = true } }) }, Win = "LastAlive" | "LastTeam" | "MostScore" | "FirstTo" (Target), DeathOut, LateJoin, Duration }`
  + optional `Start(round)`, `OnPlayerOut(round, player, reason)`, `CheckWin(round, timedOut) -> result?`, `End(round, result)` (each in pcall, warn once).
  The `round` object: `Players`, `Map`, `IsAlive`, `GetAlive`, `Eliminate(player, reason)`, `AddScore(player, n)`, `SetTeam`, `SetRole`, `Members`, `Track(instance | connection | fn)` (cleaned up), `Finish(result)` (end early), `Data` (free table).
- Server API: `Rounds.PhaseChanged`, `RoundStarted`, `PlayerOut`, `RoundEnded(round, result)`, `Rounds:GetRound()`, `:GetPhase()`, `:ForceStart()`, `:Skip()`, `:SetNext("Map"|"Mode", name)`.
  Client: `Rounds:GetPhase()`, `:TimeLeft()`, `:Options(kind)`, `:Vote(kind, option)`, `:IsSpectating()`, `:Cycle(step)`, `Rounds.Changed`, `Rounds.Result(summary)`.
- Rewards (`RoundsConfig.Rewards`: Play, Win, Places[n]) via Economy; `Wins` +1 if the profile has it; `Quests:Track("Rounds"/"Wins")`; leavers get nothing; analytics RoundJoined/RoundFinished/RoundWon.
- Admin (Rounds category): start now, skip phase, next map, next mode.
- Default UI (`DefaultUI = true`): status + timer, vote buttons, spectate bar (arrows), winner toast. Plain dev UI; a game replaces it from a reference using the client API.
- Tested solo: vote, Coin Rush (score, forced end, +90 coins), Last One Standing (death → out → NoneLeft), cleanup, lobby return, next intermission. Two test arenas in Ragdoll Sledding `ServerStorage.Maps`.
- Tested with 3 players (local server): Waiting 2/3, Coin Rush places by score with rewards 90/30/20, Last One Standing: death → spectate (camera on an alive player, arrow keys switch), a player kicked mid-round → the last alive wins; leavers are ranked last and get nothing (fixed 1.12). To drive a local server from MCP: each window is its own studio_id (server = datamodel "Server", each player = "Client").

## Combat — fists (port of SKATER First-Person Fist Combat, owner 1.12) — tested 2.12 solo
Rule (owner 1.12): ready systems first — this is SKATER's code ported, not new. Plan + design: vault `04 Workflow/Combat Port Plan (SKATER).md`.
- Files: `Kit/CombatConfig`, server `Services/Combat` (`init` = player profiles, actions, rate limits, dummies, admin; `Damage` = server hitbox check, block, damage, kill credit, sounds, hit animation; `Ragdoll` = R15/R6 BallSocket on every Motor6D), client `Modules/Combat` (first-person arms, input, hitbox, FX), `Modules/CombatCamera` (FP lock, bobbing, tilt via `Kit.Rig`), remotes `CombatAction`, `CombatHit`, `CombatFx`.
- Assets (place, not repo): `ReplicatedStorage.CombatAssets` = SKATER `Assets` (`Animations/FirstPerson|ThirdPerson`, `Models/ViewportTemp`, `VFX/HitEffects/BasicHit`) + `Sounds` (Punch, Blood, Blocked) + `Keyframes/<Style>` (KeyframeSequences: in Studio they are registered as temp ids so clips play before the owner publishes).
- Flow: LMB (hold = repeat 0.125 s) / F block / touch buttons → server checks whitelist, rate limit, cooldown, Block → plays third-person clip, tells the client → client plays the first-person clip, on its `Hit` marker casts the camera hitbox → server re-checks with its own box, attack window, distance ≤ 18, block from the front (dot ≥ −0.25) → damage, hit VFX, sound, hit reaction. Death → ragdoll, `Kills`/`Deaths` if the profile has them, `Quests:Track("Kills")`, `Combat.Killed(victim, killer)`; `RoundTeam` = no friendly fire.
- First-person arms = **separate viewmodel model under the camera with its own AnimationController** (SKATER welded them to a camera part inside the character, so its first-person clips never found their joints — fixed 2.12).
- Dummies: parts with attribute `CombatDummySpawn = "Normal" | "Attacking" | "Blocking"` → R15 dummies, respawn 3.5 s; admin can spawn one in front.
- Tested 2.12 (Ragdoll Sledding, solo): punches 13 dmg, block front 0 / back 13, attacking dummy hits the player, death → ragdoll → respawn, hit VFX, console clean. **Third-person R15 clips (Punch1/2, Block, Hit1/2) still to make** (Blender, `roblox-animation` skill, owner reviews before publishing).

## Not in v0 — backlog with conditions (owner, 2026-11-24)
Full list and reasons: vault `04 Workflow/Starter Kit.md` → «Бэклог кита». Short: rebirth; quests (done, see Quests);
offers after 2–3 deaths/fails + "Stay gift" on the Esc menu (temporary boost);
timed boosters (luck/cash xN, stacked list with timers, bottom-right or topbar); one-install library pack;
matchmaking + teleport (from Catch the Artist); juice (+N popups, button/window animations); UIKit tooltip
(hover/tap → small panel with details). Only for big games: admin abuse
events — weather/mutations/multipliers (2–10k CCU). Settings, SFX, UIShine, Tutorial, Spin done (2026-11-20).

## Warnings = debugging (owner rule 2026-11-23)
The live Error Report is the only window into what breaks for players, so every module reports
mismatches instead of hiding them:
- Missing config entry, unexpected state, data that did not arrive, a `WaitForChild` timeout →
  `warn("[Module] what is wrong", key, value)` and fall back to a safe default.
- **Once per key** (per player or per id), never every frame or every call — a 58k-line spam hides
  everything else (Catch the Artist, `Stand` in ItemConfig, 2026-11-22).
- `warn` for problems, `print` only while debugging (owner code style).
- Read the Error Report after each update; many warnings of one kind = a real bug to fix.

## Частые ошибки (никогда)
- Silent `if not x then return end` on something that should exist — warn once, then fall back.
- Writing to `profile.Data` instead of `DataService:Set` (client never sees it).
- Starting work in `Init` that yields or touches players.
- Treating an unknown product as granted.
- Putting ProfileStore anywhere a client can read it.
- Checking `player.Name` for VIP/admin — use `UserId`.
- Finding a window by name when a HUD tile has the same name (`Windows:Get` returns the first match): the social binder hit the tile, not the frame (30.11). Name tiles `<Id>Tile`, search frames with `not IsA("GuiButton")`.
- Economy transaction type that is not an `Enum.AnalyticsEconomyTransactionType` name ("Social", "Admin") → warn on every grant (1.12). Use `Gameplay` / `Shop` / `IAP` / `TimedReward` / `Onboarding` / `ContextualPurchase`; put the source in `sku` ("Social_Group", "Admin").
- Iris: `Iris.PushId` inside a loop of `Tree`s made every child widget (inputs, Run buttons) vanish (1.12) — do not use it. `Iris.State` created outside the frame gets its id from the call line, so states made in a loop can be the SAME object — call `Iris.SetNextWidgetID("<unique>")` right before each `Iris.State`.
- Viewmodel arms welded to a camera part inside the character: the Animator matches joints by Part0/Part1 names, so `HumanoidRootPart > LArm` poses never applied (2.12). Put the arms in their own model + AnimationController under the camera.
