---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Spin.luau"
lines: 104
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Spin.luau` (2026-11-20, 104 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Format = require(Kit:WaitForChild("Format"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)
local Analytics = require(script.Parent.Analytics)

local FREE_CHECK = 15

local Spin = {}

local settings = Config.Spin
local rewards = settings.Rewards
local random = Random.new()
local totalWeight = 0
local lastSpin: { [Player]: number } = {}

local function roll(): number
	local value = random:NextNumber() * totalWeight
	for index, entry in rewards do
		value -= entry.Weight
		if value <= 0 then
			return index
		end
	end
	return #rewards
end

function Spin:Chance(index: number): number
	return rewards[index].Weight / totalWeight
end

function Spin:Roll(player: Player)
	if not DataService:IsLoaded(player) then
		return { Success = false, Message = "Your data is still loading." }
	end
	local now = os.clock()
	if now - (lastSpin[player] or -math.huge) < settings.Duration then
		return { Success = false, Message = "The wheel is still spinning!" }
	end
	if not Economy:Spend(player, settings.Currency, 1, "Gameplay", "Spin") then
		return { Success = false, Message = "Not enough spins!" }
	end
	lastSpin[player] = now
	local index = roll()
	local entry = rewards[index]
	Economy:Grant(player, entry.Reward, "Gameplay", "Spin" .. index)
	Analytics:Custom(player, "SpinReward", index)
	return { Success = true, Index = index, Message = "You won " .. (entry.Name or Format.Reward(entry.Reward)) .. "!" }
end

local function refreshFree(player: Player)
	if not DataService:IsLoaded(player) then
		return
	end
	local nextFree = DataService:Get(player, { "Spin", "NextFree" }, 0)
	local now = os.time()
	if now < nextFree then
		return
	end
	if nextFree ~= 0 then
		Economy:Add(player, settings.Currency, 1, "TimedReward", "FreeSpin")
	end
	DataService:Set(player, { "Spin", "NextFree" }, now + settings.FreeEvery)
end

function Spin:Init()
	if not Config.Currencies[settings.Currency] then
		warn("[Spin] Config.Spin.Currency " .. tostring(settings.Currency) .. " is not a currency")
	end
	for index, entry in rewards do
		if type(entry.Weight) ~= "number" or entry.Weight <= 0 then
			warn("[Spin] Reward " .. index .. " needs a positive Weight")
			entry.Weight = 0
		end
		totalWeight += entry.Weight
	end
end

function Spin:Start()
	RemoteBank.Spin.OnServerInvoke = function(player)
		return self:Roll(player)
	end
	DataService:OnProfileLoaded(function(player)
		refreshFree(player)
	end)
	Players.PlayerRemoving:Connect(function(player)
		lastSpin[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(FREE_CHECK)
			for _, player in Players:GetPlayers() do
				refreshFree(player)
			end
		end
	end)
end

return Spin
```
