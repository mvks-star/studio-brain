---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Results.luau"
lines: 85
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Results.luau` (2026-12-06, 62ff3a5, 85 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Services = script.Parent.Parent
local DataService = require(Services.DataService)
local Economy = require(Services.Economy)
local Analytics = require(Services.Analytics)

local Results = {}

local function optional(name: string)
	local module = Services:FindFirstChild(name)
	if not module then
		return nil
	end
	local ok, result = pcall(require, module)
	return if ok then result else nil
end

function Results.Places(round): { Player }
	local alive = round:GetAlive()
	table.sort(alive, function(a, b)
		return (round.Score[a] or 0) > (round.Score[b] or 0)
	end)
	local places, leavers = alive, {}
	for i = #round.OutOrder, 1, -1 do
		local player = round.OutOrder[i]
		table.insert(if round.Left[player] then leavers else places, player)
	end
	return table.move(leavers, 1, #leavers, #places + 1, places)
end

function Results.Reward(round, result, rewards)
	local Quests = optional("Quests")
	local winners = {}
	for _, player in result.Winners or {} do
		winners[player] = true
	end
	for place, player in result.Places do
		if player.Parent and not round.Left[player] and DataService:IsLoaded(player) then
			local sku = "Round_" .. round.ModeId
			if rewards.Play then
				Economy:Grant(player, rewards.Play, "Gameplay", sku)
			end
			if rewards.Places and rewards.Places[place] then
				Economy:Grant(player, rewards.Places[place], "Gameplay", sku .. "_Place" .. place)
			end
			if winners[player] then
				if rewards.Win then
					Economy:Grant(player, rewards.Win, "Gameplay", sku .. "_Win")
				end
				if DataService:Get(player, "Wins") ~= nil then
					DataService:Increment(player, "Wins", 1)
				end
				if Quests then
					Quests:Track(player, "Wins", 1)
				end
				Analytics:Custom(player, "RoundWon")
			end
			if Quests then
				Quests:Track(player, "Rounds", 1)
			end
			Analytics:Custom(player, "RoundFinished", place)
		end
	end
end

function Results.Summary(round, result)
	local winners, places = {}, {}
	for _, player in result.Winners or {} do
		table.insert(winners, player.Name)
	end
	for _, player in result.Places do
		table.insert(places, { Name = player.Name, UserId = player.UserId, Score = round.Score[player] or 0, Team = round.Team[player] })
	end
	return {
		RoundId = round.Id,
		Mode = round.Mode.Name or round.ModeId,
		Map = round.Map and round.Map:GetAttribute("MapName") or nil,
		Reason = result.Reason,
		WinnerTeam = result.WinnerTeam,
		Winners = winners,
		Places = places,
	}
end

return Results
```
