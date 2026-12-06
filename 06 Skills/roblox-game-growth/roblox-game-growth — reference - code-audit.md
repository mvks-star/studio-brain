---
type: source
tags: [snapshot, roblox-game-growth]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-game-growth/reference/code-audit.md"
---
> Снимок `rstudio-skills/roblox-game-growth/reference/code-audit.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-game-growth]] · Репозиторий: [[rstudio-skills]]

# Code audit — bugs that silently kill retention or revenue

Run before recommending features. Each item: how to detect → fix pattern. Anything here that is
live in production is **P0**.

## Process

1. Compare the local code folder with Studio (sizes/sources via Studio MCP). Studio is what ships.
   If they differ, ask whether a sync tool (Rojo/Argon) is in use — it can silently revert work.
2. Check for backup folders (e.g. `ServerStorage.ScriptBackups`) and compare: a live script equal to
   its "_old" backup means a rework was lost.
3. **Play-test once** and read the console. `Error during Init - <Service>` = that whole system is
   off for every player.
4. Check the public `updated` timestamp to know if a broken build may already be live.

## Checklist

### Data & saves
- **Mixed tables in saved data** (array part + string keys in one table, e.g. `table.insert(Tools, name)`
  and `Tools[id] = true`). DataStore JSON keeps only the array part → silent item loss.
  Detect: grep for `table.insert(data.` and `data.X[...] = true` on the same field; test with
  `HttpService:JSONEncode`. Fix: one dictionary + a versioned migration on profile load.
- Template fields that code reads but the template lacks (nil errors), or fields in the template
  that nothing uses (planned systems never built — list them as opportunities).
- Services calling a method the data module doesn't have (e.g. `OnProfileLoaded`) → Init failure.
- Event currency never converted/cleared when the event ends.

### Purchases
- **More than one `MarketplaceService.ProcessReceipt` assignment** — only the last one wins; other
  products are granted nothing. Fix: one controller, services register handlers.
- Handlers returning `PurchaseGranted` when nothing was given (target left, no valid object).
  Fix: validate before prompting; on the server give a fallback/credit, never eat Robux.
- Handlers that error (nil access) — receipts retry forever, player gets nothing.
- Dev products prompted from client code without a server handler.
- Game passes checked only once at join without `PromptGamePassPurchaseFinished` → buyers must
  rejoin.

### Trusting the client
- Wins, rewards, currency or escapes granted from a client `RemoteEvent` without server checks.
  Fix: server tracks progress (items used, collectibles count, time) and validates.
- Anti-cheat that **kicks** legit fast players. Prefer ignore + log.
- Remotes without rate limits / type checks on arguments.

### Onboarding & UX
- Starting tools (flashlight, weapon) granted through a service that can fail → new players start
  without the core tool.
- Front-loaded tutorials; menus required before first action; no auto-equip.
- **ClickDetector-only interactions** (puzzles, buttons) — unreliable on gamepad; check touch too.
- Code-set text (RichText, typewriter effects, notifications) that bypasses auto-translation.
- Popups that open during the tutorial.

### Analytics
- Funnel step names that don't match the action (copy-paste labels) → misleading dashboards.
- Missing steps between milestones (can't see where players quit).
- No event for the win/escape, run time or deaths.

### Gameplay balance
- Threat that never reaches new players early (no tension in first minutes) or that one-shots them
  on first contact (frustration).
- Server size vs threat count (one AI enemy for 20 players = most never see it).
- Teleport/rejoin after a win that sends players to random servers (breaks friend groups).

## Report format

For each finding: file:line, what happens to the player, how it was verified (play-test output,
JSONEncode test, grep), and the fix. Mark verified vs suspected.
