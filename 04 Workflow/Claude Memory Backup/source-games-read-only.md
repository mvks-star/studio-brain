---
name: source-games-read-only
description: "When auditing user's games for the Starter Kit, fixes go into the kit, never into the source game"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 0c5411e3-d6cf-436c-b5d0-09627bc218c7
  modified: 2026-11-19T18:10:07.474Z
---

When I audit a user's Roblox game (e.g. Catch the Artist) for the Starter Kit, "дописать" means fix it in the kit (`rstudio-skills/roblox-starter-kit`), not in the source game. Don't edit the source game unless asked. MarketplaceController from Catch the Artist must be taken as-is (user said don't touch it).

**Why:** user clarified 2026-11-19; source games are live/shared and only serve as references.
**How to apply:** label audit items "в ките"; decisions live in vault `04 Workflow/Starter Kit.md`. Related: [[starter-kit]]
