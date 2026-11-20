---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Playtime.luau"
lines: 78
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Playtime.luau` (2026-11-20, 78 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Format = require(Kit:WaitForChild("Format"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local Economy = require(script.Parent.Economy)
local Analytics = require(script.Parent.Analytics)

local ATTRIBUTE_START = "PlaytimeStart"
local ATTRIBUTE_CLAIMED = "PlaytimeClaimed"

local Playtime = {}

local sessionStart: { [Player]: number } = {}
local claimed: { [Player]: { [string]: boolean } } = {}

local function syncClaimed(player: Player)
	local ids = {}
	for id in claimed[player] do
		table.insert(ids, id)
	end
	table.sort(ids)
	player:SetAttribute(ATTRIBUTE_CLAIMED, table.concat(ids, ","))
end

local function onPlayerAdded(player: Player)
	sessionStart[player] = workspace:GetServerTimeNow()
	claimed[player] = {}
	player:SetAttribute(ATTRIBUTE_START, sessionStart[player])
	syncClaimed(player)
end

function Playtime:Claim(player: Player, rewardId: unknown)
	if typeof(rewardId) ~= "string" then
		return { Success = false, Message = "Invalid reward." }
	end
	local start = sessionStart[player]
	local list = claimed[player]
	local entry = Config.GetPlaytime(rewardId)
	if not start or not list or not entry then
		return { Success = false, Message = "Invalid reward." }
	end
	if list[rewardId] then
		return { Success = false, Message = "Already claimed." }
	end
	if workspace:GetServerTimeNow() - start < entry.Time then
		return { Success = false, Message = "Not ready yet." }
	end
	if not Economy:Grant(player, entry.Reward, "TimedReward", "Playtime" .. rewardId) then
		return { Success = false, Message = "Your data is still loading." }
	end

	list[rewardId] = true
	syncClaimed(player)
	local step = tonumber(rewardId)
	if step then
		Analytics:Funnel(player, "Playtime", step, "Claimed " .. rewardId)
	end
	return { Success = true, Message = Format.Reward(entry.Reward) .. "!" }
end

function Playtime:Start()
	RemoteBank.ClaimPlaytime.OnServerInvoke = function(player, rewardId)
		return self:Claim(player, rewardId)
	end
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(function(player)
		sessionStart[player] = nil
		claimed[player] = nil
	end)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

return Playtime
```
