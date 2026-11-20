---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Daily.luau"
lines: 53
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Daily.luau` (2026-11-20, 53 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Format = require(Kit:WaitForChild("Format"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)
local Analytics = require(script.Parent.Analytics)

local SECONDS_PER_DAY = 86400

local Daily = {}

function Daily:Today(): number
	return math.floor(os.time() / SECONDS_PER_DAY)
end

function Daily:CanClaim(player: Player): boolean
	local last = DataService:Get(player, { "Daily", "LastClaimDay" }, 0)
	return self:Today() > last
end

function Daily:Claim(player: Player)
	if not DataService:IsLoaded(player) then
		return { Success = false, Message = "Your data is still loading." }
	end
	if not self:CanClaim(player) then
		return { Success = false, Message = "Come back tomorrow!" }
	end

	local days = Config.Daily.Days
	local day = DataService:Get(player, { "Daily", "Day" }, 1)
	if not days[day] then
		day = 1
	end
	local reward = days[day]

	DataService:Set(player, { "Daily", "LastClaimDay" }, self:Today())
	DataService:Set(player, { "Daily", "Day" }, if day >= #days then 1 else day + 1)
	Economy:Grant(player, reward, "TimedReward", "Daily" .. day)
	Analytics:Custom(player, "DailyClaimed", day)

	return { Success = true, Message = "Day " .. day .. ": " .. Format.Reward(reward) .. "!", Day = day }
end

function Daily:Start()
	RemoteBank.ClaimDaily.OnServerInvoke = function(player)
		return self:Claim(player)
	end
end

return Daily
```
