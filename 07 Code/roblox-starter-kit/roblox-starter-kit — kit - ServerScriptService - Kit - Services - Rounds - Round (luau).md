---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Round.luau"
lines: 161
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Rounds/Round.luau` (2026-12-06, 62ff3a5, 161 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local ATTRIBUTES = { "InRound", "RoundAlive", "RoundTeam", "RoundRole", "RoundScore" }

local Round = {}
Round.__index = Round

function Round.new(id: number, modeId: string, mode, map: Instance?)
	return setmetatable({
		Id = id,
		ModeId = modeId,
		Mode = mode,
		Map = map,
		Players = {},
		Alive = {},
		Left = {},
		Team = {},
		Role = {},
		Score = {},
		TeamScore = {},
		OutOrder = {},
		Frozen = {},
		Data = {},
		Finished = nil,
		Done = false,
		StartTeams = 0,
		OnOut = nil,
		_cleanup = {},
	}, Round)
end

function Round:Add(player: Player)
	if self.Alive[player] ~= nil then
		return
	end
	table.insert(self.Players, player)
	self.Alive[player] = true
	self.Score[player] = 0
	player:SetAttribute("InRound", true)
	player:SetAttribute("RoundAlive", true)
	player:SetAttribute("RoundScore", 0)
end

function Round:IsIn(player: Player): boolean
	return self.Alive[player] ~= nil
end

function Round:IsAlive(player: Player): boolean
	return self.Alive[player] == true
end

function Round:GetAlive(): { Player }
	local list = {}
	for _, player in self.Players do
		if self.Alive[player] then
			table.insert(list, player)
		end
	end
	return list
end

function Round:Eliminate(player: Player, reason: string?): boolean
	if self.Alive[player] ~= true then
		return false
	end
	self.Alive[player] = false
	table.insert(self.OutOrder, player)
	if player.Parent then
		player:SetAttribute("RoundAlive", false)
	end
	if self.OnOut then
		self.OnOut(player, reason or "Out")
	end
	return true
end

function Round:MarkLeft(player: Player)
	if self:IsIn(player) then
		self.Left[player] = true
		self:Eliminate(player, "Left")
	end
end

function Round:SetTeam(player: Player, team: string?)
	self.Team[player] = team
	player:SetAttribute("RoundTeam", team)
end

function Round:SetRole(player: Player, role: string?)
	self.Role[player] = role
	player:SetAttribute("RoundRole", role)
end

function Round:Members(team: string): { Player }
	local list = {}
	for _, player in self.Players do
		if self.Team[player] == team then
			table.insert(list, player)
		end
	end
	return list
end

function Round:TeamNames(aliveOnly: boolean?): { string }
	local seen, list = {}, {}
	for _, player in self.Players do
		local team = self.Team[player]
		if team and not seen[team] and (not aliveOnly or self.Alive[player]) then
			seen[team] = true
			table.insert(list, team)
		end
	end
	return list
end

function Round:AddScore(player: Player, amount: number)
	if not self:IsIn(player) then
		return
	end
	self.Score[player] += amount
	player:SetAttribute("RoundScore", self.Score[player])
	local team = self.Team[player]
	if team then
		self.TeamScore[team] = (self.TeamScore[team] or 0) + amount
	end
end

function Round:Finish(result)
	self.Finished = result or {}
end

function Round:Track(item)
	table.insert(self._cleanup, item)
	return item
end

function Round:Cleanup()
	self.Done = true
	for i = #self._cleanup, 1, -1 do
		local item = self._cleanup[i]
		if typeof(item) == "RBXScriptConnection" then
			item:Disconnect()
		elseif typeof(item) == "Instance" then
			item:Destroy()
		elseif type(item) == "function" then
			local ok, err = pcall(item)
			if not ok then
				warn("[Rounds] Cleanup function failed: " .. tostring(err))
			end
		end
	end
	table.clear(self._cleanup)
	for _, player in self.Players do
		if player.Parent then
			for _, name in ATTRIBUTES do
				player:SetAttribute(name, nil)
			end
		end
	end
end

return Round
```
