---
type: source
tags: [snapshot, catch-the-artist]
status: snapshot
updated: 2026-11-20
source: "r-projects/Catch-the-Artist/P0-FIXES-2026-11-18.md"
---
> Снимок `r-projects/Catch-the-Artist/P0-FIXES-2026-11-18.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Catch the Artist]] · Репозиторий: [[r-projects]]

# P0 fixes — 2026-11-18

Done by Claude in Studio. **Saved, not published**: lobby saved as version **2176**, match as **559**.
Live players still run Game 546 / lobby 2150 until the owner publishes both places.

**Backups:** every script changed here was first copied, in each place, to
`ServerStorage._Backup_2026-11-18_P0` (`Configs_before` = the old Configs folder). Place version
history also has the pre-fix versions (lobby ≤ 2175, match ≤ 558).

**Play-tested (1 player, Studio):**
- Lobby: no module failed. Off the pad the HUD showed the estimate `~50%`, on the pad `100%` (exact).
  The AFK button takes you off the pad and blocks re-joining until you turn it off.
  The analytics session id is set, and the MatchLoop funnel event fires.
- Match: no module failed. Every match product, asked for at the wrong moment, returned a reason
  and showed **no** purchase prompt. A swap without a paid token was refused. The chance reads 100% with 1 player.
- **Not tested:** a real match with 3+ players, real purchases, or the lobby → match → lobby teleport
  (it needs a published build or a multi-client test).

## P0.1 — one config for both places

`ReplicatedStorage.Modules.Configs` is now **byte-for-byte the same** in both places (checked by hash): ProductsConfig,
ItemConfig, RoundConfig, QuestsConfig, ThemeConfig, MapConfig, plus the new `ImposterOdds` and `_README`.

| File | What was kept |
|---|---|
| ProductsConfig | **lobby** values: Cash 2,500 … 450,000, the real chair list. The match had 1,000 … 100,000 and an old chair list (TreeStump, Crate, …) that exists nowhere. Match-only products kept in their own section. Throne (3612445675) kept in ProductToItem only. Sections and `Where` (Lobby / Match / Both) are commented in the file |
| ItemConfig | lobby version (newer Balloon emote that resets the head; VIP title 999,000 / Mythic) |
| RoundConfig | match values + new `Queue` (lobby pad) and `Imposter` (weights) sections |
| ThemeConfig, MapConfig | match versions (the lobby didn't use them) |

Lobby new-player imposter weight was 10, match 5 → both 5 now (`RoundConfig.Imposter.BaseWeight`).

**[You] — make it a Package (one time, ~2 min).** Claude doesn't upload to Roblox (rstudio-skills NO-UPLOADS rule):
1. Lobby Studio → right-click `ReplicatedStorage.Modules.Configs` → **Convert to Package** (owner: the group).
2. Match Studio → delete `ReplicatedStorage.Modules.Configs` → Toolbox → Inventory → My Packages (group) →
   insert into `ReplicatedStorage.Modules`, name it `Configs`.
3. In both places select it → PackageLink → **AutoUpdate = true**.
4. From then on: edit in one place → right-click → **Publish Changes**.

(The Creator Dashboard thing you were thinking of is *Experience Configs* / ConfigService: good for live-tuned
numbers like prices or draw times without a publish, not for product id tables. Can be added later for A/B tests.)

## P0.2 — purchases charged without effect (match) + architecture

- Every match product button now calls `RemoteBank.RequestProduct:InvokeServer("<Key>")`. The **server** checks
  `ProductRules[Key].CanUse` and only then shows the prompt; wrong moment → a notification with the reason, no prompt.
- If the moment passes while the prompt is open, the purchase is still granted and saved as a **free credit**
  (`data.ProductCredits`), used automatically on the next press. Become Imposter turns into an Imposter ticket.
  A paid "Choose Next Theme" that never got its turn becomes a credit at match end.
- `ProcessReceipt` (both places) remembers PurchaseIds in the profile (`data.PurchaseIds`, last 100), so a re-delivered
  receipt is never granted twice. A product from the other place is left for that place (Roblox re-delivers on the next join).
- Why not "just don't grant": the Roblox docs say a purchase left `NotProcessedYet` is **never refunded**; it hangs.
- Match shop (`RoundShop` BuyItem/EquipItem) switched off on the server too; gift remotes removed from the match.
- **Adding a match product now** = id in ProductsConfig section 4 + an entry in
  `MarketplaceController.ProductRules` + a button calling `RequestProduct`. Same pattern the WispPack already used.

## P0.3 — gift exploit (fixed in the lobby, removed in the match)

**How it worked:** a RemoteEvent's arguments are whatever the client sends. Exploit programs ("executors") let a
player run their own Lua on their own client, so they can call any remote with any values. The old server stored
`SetGiftIntent(target, productId, isGift, realGamepassId)` as sent and, when the purchase receipt came, granted
**`realGamepassId`** — the pass id the client chose. So: buy the cheapest gift product (e.g. Color Wheel gift) but
send VIP's pass id → the target (an alt account) gets VIP. Same for any pass.

**Rule:** never trust what the client says about *what* to grant or *how much*. The client may only say what it
*wants* (who, which product); the server looks up the rest in its own config.

**Now:** the server takes only (target, product); the pass comes from `ProductsConfig.Gifts` → `GamePasses`; the target
must be in the server, not you, not owning the pass; the choice expires after 120 s. If the friend left before the
receipt, the buyer gets the pass/Cash. A stale gift choice can no longer redirect your own Cash purchase.

## P0.4 — module loader

`Initialize` (server + client, both places): each module's `Init` runs in `xpcall`; a failing module is skipped with a
warning and the rest still start. Failed names go to the server attribute `workspace.FailedModules`.
The lobby client loader keeps the event RSVP prompt (20 s after join).

## P0.5 — imposter chance

Why it jumped:
- **Lobby:** two modules wrote the same attribute. LobbyService counted against all ~50 players in the lobby server
  (changes on every join/leave), MatchmakingManager against the pad. Also 2 imposters from 7 vs 8 in the match.
- **Match:** counted on join before the profile loaded (showed 0 until someone left), and recounted after roles were
  given and on every elimination.

Now `Configs.ImposterOdds` computes the **exact** chance with the same rules as `RoundSystem:AssignRoles`
(tickets first, then weighted draw without replacement; 1 imposter under 8 players, 2 from 8). Lobby: one writer
(MatchmakingManager): exact on the pad, `~estimate` off the pad (fullest pad + you). Match: recounted when profiles
load, then **frozen** once roles are given.

## P0.6 — analytics

`FunnelTracker` is one identical file in both places. The analytics session id travels lobby → match → lobby in TeleportData.
- **MatchLoop** funnel: Lobby Join → Queued → Teleported To Match → Match Started → Match Finished → Back In Lobby → Second Match Started
- **Onboarding** funnel (new accounts only): Joined → Queued → Match Started → First Drawing Done → First Vote → Match Finished → Back In Lobby → Second Match Started
- Custom events: `QueueWaitSeconds`, `MatchLengthSeconds` (draw time, players), `MatchEnd` (winner, won/lost, role), `LeftMidMatch` (stage, role)
- **Economy events** for every Cash change via `PlayerController:AddCash(…, reason, type)`: match rewards, quests, daily, obby,
  group, invite, Cash packs (IAP), shop spending (Shop:Category/Item)
- Quests funnel step 1 renamed "Quests Loaded" (honest name). Removed: SessionTime, RoundsProgression, Purchasing (old calls are no-ops).
- New funnels show in Creator Hub a day or two after the publish.

## Remote audit (both RemoteBanks)

| Place | Result |
|---|---|
| Lobby | 27 match-only remotes nobody used → removed. **`SetAFK` was fired by the AFK button but nothing listened → the AFK button did nothing.** Now it works (off the pad, can't be queued). `SitAnimation`, `StopAnimations`, `ShakeElimination`, `DisableControls` kept (shared client modules listen) |
| Match | 18 removed (unused, or listened with nobody sending: `SendDrawing`, `BuyItem`, `EquipItem`, gifts, shared drawing). `RequestProduct` added. Bank regrouped with comments |

Found during the audit (security, fixed):
- **`ExecuteSwap` had no payment check**: an exploiter imposter could swap drawings for free, any number of times.
  Now each swap needs a token that only the Swap Drawings purchase gives.
- **`StartSpectateCanvas` let players still in the round watch any canvas live**: an imposter could read the theme
  for free. Now only players out of the round can spectate.

Found, not fixed (decide):
- Match world leaderboards (Imposter / Innocent / Obby boards in `Workspace.Folder`) listen to `LeaderboardUpdated`,
  but the match never sends it → they stay empty. Hide them or add the lobby's LeaderboardManager.
- `ThemeConfig` still has the **HALLOWEEN** category in rotation (mid-November).
- Pay-to-win products (Kill All Innocents / Imposters, Reveal Imposters, Become Imposter) still exist — see TODO §5.

## [You] before publishing

1. Play one real match with 3+ accounts (or Studio Test → Clients 3): queue → match → vote → end → Return.
2. Buy one cheap product in the match at a wrong moment (should not prompt) and at the right moment.
3. Publish **both** places the same day (shared Configs).

## Follow-up the same day (match saved as v564, not published)

- **Configs is a Package now** (id 80457987261505, version 2 in both places, all files identical — checked).
  ThemeConfig was edited in the **match** copy → **[You]: right-click `ReplicatedStorage.Modules.Configs` in the match →
  Publish Changes**; the lobby picks it up (AutoUpdate). Claude doesn't publish packages (NO-UPLOADS rule).
- **Themes:** HALLOWEEN removed (config + `ThemeHandler` client list + its header in ChooseThemeFrame), +2 indirect themes
  in every category, new categories **NATURE** and **JOBS** (12 each). Fixed on the way: the **Food** category never
  showed in the paid "Choose Next Theme" menu (its header frame `FoodSubjectTitle` didn't exist) and the menu order was
  random (`pairs`). The Halloween header became Food; Nature and Jobs are recoloured copies. Rule for new themes is in
  the ThemeConfig header: a group of things, never one exact object.
- **Auto return:** `GameEndFrame.Main.LobbyTitle` counts "Returning to lobby in 10…" → teleports (same TeleportData as the
  Return button). Starts when the end screen finishes animating; pauses while a Double Reward prompt is open (max 30 s);
  on teleport failure shows "Couldn't return to lobby. Press Return to try again." Play-tested in Studio (countdown OK;
  Studio can't teleport, so the failure text showed — expected).
- **Spectate (code review, not multi-player tested):** works with the new server guard (eliminated players are removed
  from RoundPlayers before InRound=false). Risk noted: the server pulls the watched player's full canvas (~590 KB)
  every 0.5 s per spectated target (`RoundAbilities` spectate loop) — heavy upload for the drawer; consider 1–1.5 s or a
  smaller copy. Players voted out are not auto-spectating; they must press Spectate.
- **Spectator looks (preview only, no game code):** `Workspace.SpectatorLooks_Preview` in the match, 5 clones of
  `SpectatorTemplateRig`: Pencil Sketch (graphite outline, paper fill), **Afterglow** (Highlight FillTransparency −10 with
  white fill → blown-out golden glow; cyan at −10 gives a glossy hologram, pink/purple just saturate), Ink Spirit (floats,
  fades at the legs, ink smoke), Chalk Ghost (ForceField shimmer + chalk dust), Crayon Scribble (crayon colour per limb).
  **[You]: delete the folder before publishing**, or tell Claude which look to wire into `SpectateManager:ApplyGhostEffect`
  (today it only sets transparency 0.6 on the spectator's own client — others don't see it).

## Showcase camera + animation audit (match v569, lobby v2179, not published)

**Showcase camera:** `VoteManager:AnimateCanvasShowcase` now lowers the whole shot (camera and its target) by
`SHOWCASE_CAMERA_DROP = 0.5` studs (top of the function; 0 = old shot; owner chose 0.5, match v570). Not checked by eye: the
Studio viewport rendered black for screen_capture this session. Preview: `Workspace._ShowcaseTest` (dummy on chair 1 +
a copy of the lifted canvas, real canvas untouched; it deletes itself when the game runs).

**Animation audit — problems found and fixed:**
1. **Lobby leaderboard rigs froze after the first refresh**: `LeaderboardManager` stopped and destroyed every track,
   then asked AnimationManager for the same animation, which thought it was still playing and did nothing.
2. Same silent failure after anything else stopped the tracks (`EasyRagdoll`, `CutsceneService`).
3. Sitting pose "popped": the server's `SitAnimation` and the client's Sitting state both picked a random pose.
4. Lobby version: a retrying load could finish after a `StopAll` and start the animation anyway (stuck Practice drawing).
5. Elimination emote (server, `RoundSystem`) was never stopped; looped emotes kept playing over the spectator pose.
6. Cleanup listened to `workspace.DescendantRemoving` (runs for every removed instance, thousands on a map swap).
7. No track priority set: the default `Animate` (sit/idle) could override managed animations.

**Fix:** one `AnimationManager` (identical in both places): per-character state, tracks loaded once and reused,
restart/reload when a track was stopped or destroyed elsewhere, load tokens cancel stale loads, `PlayRandom` keeps a
current pose from the same list, Action priority, `LIFT_CANVAS` one-shot, cleanup on the character's own
Destroying/AncestryChanged, `Init` idempotent and client-only. `LeaderboardManager` no longer destroys tracks;
`RoundSystem` stops and frees the emote after it played.
**Tested:** match play test (play → outside stop+destroy → play again restarts; sit twice keeps the same pose; stop works);
lobby play test (no failed modules; ShopRig and the 3 leaderboard rigs each play exactly one track).
Not changed: `InventoryManager` / `VisualItemsManager` emote previews in ViewportFrames (fresh rig each time, fine),
`CosmeticRig` / `ShopRig` `LoopedAnimation` in the match (load once on the server, fine).

## Pen skins on the table lie flat (match v572, not published)

`ChairManager:UnequipPen` puts the equipped pen skin on the table: the longest axis along the table's static pen, and
now the **thinnest** axis up (before: the model's own Y stayed up, so flat pens lay on their edge). Checked by numbers:
MagicWand now (0, −45, 0) instead of (0, −45, 90), height above the table 1.19 → 0.25. Also fixed: GoldPen,
FountainPen, FeatherQuill, Carrot, ScythePen, ZombieHandPen/SuperEvilPen (slightly). Round pens unchanged.
Old version: `ServerStorage._Backup_2026-11-18_P0.ChairManager_before_pen_flat`. Not checked by eye (viewport black).
