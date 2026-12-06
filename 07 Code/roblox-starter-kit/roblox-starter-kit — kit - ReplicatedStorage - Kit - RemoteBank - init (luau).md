---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/RemoteBank/init.luau"
lines: 22
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/RemoteBank/init.luau` (2026-12-06, 62ff3a5, 22 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local TypedRemote = require(script.TypedRemote)

return {
	BuyItem = TypedRemote.func("BuyItem"),
	ClaimDaily = TypedRemote.func("ClaimDaily"),
	ClaimPlaytime = TypedRemote.func("ClaimPlaytime"),
	RedeemCode = TypedRemote.func("RedeemCode"),
	SetSetting = TypedRemote.func("SetSetting"),
	TutorialStep = TypedRemote.func("TutorialStep"),
	Spin = TypedRemote.func("Spin"),
	Inventory = TypedRemote.func("Inventory"),
	Quests = TypedRemote.func("Quests"),
	Social = TypedRemote.func("Social"),
	Admin = TypedRemote.func("Admin"),
	Rounds = TypedRemote.func("Rounds"),
	RoundResult = TypedRemote.event("RoundResult"),
	CombatAction = TypedRemote.event("CombatAction"),
	CombatHit = TypedRemote.event("CombatHit"),
	CombatFx = TypedRemote.event("CombatFx"),
	Notify = TypedRemote.event("Notify"),
}
```
