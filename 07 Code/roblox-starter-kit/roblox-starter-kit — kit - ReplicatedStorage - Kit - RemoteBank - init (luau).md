---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ReplicatedStorage/Kit/RemoteBank/init.luau"
lines: 12
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ReplicatedStorage/Kit/RemoteBank/init.luau` (2026-11-20, 12 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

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
	Notify = TypedRemote.event("Notify"),
}
```
