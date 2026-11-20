---
type: source
tags: [snapshot, roblox-starter-kit]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/SKILL.md"
---
> Снимок `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/SKILL.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]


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

## Not in v0 (planned v1)
Rebirth, spin (1 h), daily challenges (3 random of 10), invite reward, UIMotion hover/open animations
on the HUD. Settings, SFX, UIShine and Tutorial are done and tested (2026-11-20).

## Частые ошибки (никогда)
- Writing to `profile.Data` instead of `DataService:Set` (client never sees it).
- Starting work in `Init` that yields or touches players.
- Treating an unknown product as granted.
- Putting ProfileStore anywhere a client can read it.
- Checking `player.Name` for VIP/admin — use `UserId`.
