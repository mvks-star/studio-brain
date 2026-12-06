---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/RoundsConfig.luau"
lines: 37
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/RoundsConfig.luau` (2026-12-06, 62ff3a5, 37 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local RoundsConfig = {}

RoundsConfig.Enabled = true

RoundsConfig.MinPlayers = 2
RoundsConfig.StudioMinPlayers = 1
RoundsConfig.MaxPlayers = 0

RoundsConfig.Phases = {
	Intermission = 15,
	Starting = 3,
	Playing = 120,
	Ending = 6,
}

RoundsConfig.LateJoin = "Spectate"

RoundsConfig.MapsFolder = "Maps"
RoundsConfig.MapSelect = "Vote"

RoundsConfig.Modes = { "LastStanding", "Collect" }
RoundsConfig.ModeSelect = "Vote"

RoundsConfig.Vote = { Options = 3 }

RoundsConfig.ReturnToLobby = true

RoundsConfig.Rewards = {
	Play = { Coins = 10 },
	Win = { Coins = 50 },
	Places = { { Coins = 30 }, { Coins = 20 }, { Coins = 10 } },
}

RoundsConfig.DefaultUI = true

return RoundsConfig
```
