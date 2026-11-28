---
type: deliverable
tags: [report, starter-kit, scripting, catch-the-artist]
status: draft
updated: 2026-11-28
source: "rstudio-skills/roblox-starter-kit/kit (origin/main 28.11): 29 Luau files, ~3,850 lines; tested in Studio 20.11 and in Ragdoll Sledding 26.11"
---
> Отчёт для владельца [[Catch the Artist]] (EN). Основа: [[Starter Kit]]. Связано: [[Owner Report — AI Games on Roblox]]

# Starter Kit — scripting overview

**What it is:** a reusable, config-driven scripting base that gives any new Roblox game its core systems on day one, so the game-specific work starts at ~60-70 % done. Scripting only; art and UI style are separate.

## Systems
| System | What it does |
|---|---|
| **DataService** | Player saving on ProfileStore + Replica: session locking (no duplication), no wipes, versioned migrations, live replication to the client |
| **Economy** | Currencies with server-side validation; every change goes through one place (logged to analytics) |
| **Shop** | Server-checked purchases with in-game currency (price and ownership validated on the server) |
| **Marketplace** | Robux developer products and gamepasses: receipt handling that never loses or double-grants a purchase |
| **Daily rewards** | Streak that does not reset unfairly |
| **Playtime gifts** | Rewards for time in session |
| **Codes** | Redeemable codes from one config file, one use per player |
| **Spin** | Reward wheel with server-side odds |
| **Tutorial** | First-minute steps tracked per player |
| **Settings** | Player settings saved with the profile |
| **Leaderboard** | Global leaderboards (OrderedDataStore) |
| **Analytics** | Funnel, economy and custom events (Roblox AnalyticsService) |
| Shared | Config (all numbers in one file), typed RemoteBank (one place for all remotes), Format (numbers/time), Path, Rig (R6/R15 helper) |
| Client | HUD, windows, player data mirror, settings, SFX, spin, tutorial, UI shine |

## How it is built (modularity)
- **One module per system.** A server boot script loads every module in `Services` automatically (fixed order for the core, then the rest), each inside `pcall`: one broken system logs a warning and does not stop the others.
- **Game code plugs in without touching the kit:** modules in `ServerScriptService.Game` are loaded after the kit (used by Ragdoll Sledding: SledService and friends).
- **Dependencies are one-directional:** feature systems (Daily, Playtime, Codes, Spin, Shop, Tutorial, Settings, Leaderboard) depend only on the three core modules (DataService, Economy, Analytics), never on each other — any feature can be removed or replaced alone.
- **Config-driven:** prices, rewards, product ids and codes live in config files, not in the logic.
- **Security:** the server is the authority for money, purchases and rewards; the client only displays.

## Proof
- Built and tested in Studio on 20.11 (settings, SFX, shine, tutorial, spin).
- Installed in the test game Ragdoll Sledding on 26.11: a full run → coins saved and restored after rejoin.

## Next
Per-feature on/off switches in Config, unit tests for the core modules, and a small catalogue of extra systems (inventory, quests, round/lobby flow).
