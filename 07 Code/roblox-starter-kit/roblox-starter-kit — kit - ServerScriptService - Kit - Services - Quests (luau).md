---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Quests.luau"
lines: 246
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Quests.luau` (2026-12-06, 62ff3a5, 246 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("QuestsConfig"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)
local Analytics = require(script.Parent.Analytics)
local Marketplace = require(script.Parent.Marketplace)

local COOLDOWN = 0.2

local Quests = {}

local lastTry: { [Player]: number } = {}

local function result(ok: boolean, message: string)
	return { Success = ok, Message = message }
end

local function pick(player: Player, setId: string, period: number)
	local pool = Cfg.Pools[setId]
	local count = math.min(Cfg.Sets[setId].Count, #pool)
	local rng = Random.new(period * 7919 + player.UserId % 100003)
	local order = {}
	for i = 1, #pool do
		order[i] = i
	end
	for i = #order, 2, -1 do
		local j = rng:NextInteger(1, i)
		order[i], order[j] = order[j], order[i]
	end
	local list = {}
	for i = 1, count do
		table.insert(list, { Id = pool[order[i]].Id, Progress = 0, Claimed = false })
	end
	return list
end

local function ensure(player: Player, setId: string)
	local period = Cfg.PeriodIndex(setId)
	if type(DataService:Get(player, "Quests")) ~= "table" then
		DataService:Set(player, "Quests", {})
	end
	local set = DataService:Get(player, { "Quests", setId })
	if type(set) ~= "table" or set.Period ~= period then
		set = { Period = period, List = pick(player, setId, period), Bonus = false }
		DataService:Set(player, { "Quests", setId }, set)
	end
	return set
end

function Quests:Get(player: Player, setId: string)
	if not DataService:IsLoaded(player) then
		return nil
	end
	return ensure(player, setId)
end

function Quests:Track(player: Player, key: string, amount: number?)
	amount = amount or 1
	if amount <= 0 or not DataService:IsLoaded(player) then
		return
	end
	for _, setId in Cfg.SetOrder do
		local set = ensure(player, setId)
		for i, entry in set.List do
			local quest = Cfg.Find(setId, entry.Id)
			if quest and quest.Track == key and not entry.Claimed and entry.Progress < quest.Goal then
				local value = math.min(quest.Goal, entry.Progress + amount)
				DataService:Set(player, { "Quests", setId, "List", i, "Progress" }, value)
				if value >= quest.Goal then
					RemoteBank.Notify:FireClient(player, "Quest complete: " .. quest.Title .. "! Claim your reward.")
					Analytics:Custom(player, "QuestCompleted_" .. setId)
				end
			end
		end
	end
end

local function grant(player: Player, reward, sku: string): boolean
	return Economy:Add(player, reward.Currency, reward.Amount, Enum.AnalyticsEconomyTransactionType.Gameplay.Name, sku) ~= nil
end

function Quests:Claim(player: Player, setId: string, index: number)
	local set = ensure(player, setId)
	local entry = set.List[index]
	local quest = entry and Cfg.Find(setId, entry.Id)
	if not quest then
		return result(false, "Quest not found.")
	end
	if entry.Claimed then
		return result(false, "Already claimed.")
	end
	if entry.Progress < quest.Goal then
		return result(false, "Not finished yet.")
	end
	DataService:Set(player, { "Quests", setId, "List", index, "Claimed" }, true)
	grant(player, quest.Reward, "Quest_" .. quest.Id)
	Analytics:Custom(player, "QuestClaimed_" .. setId)
	return result(true, "+" .. quest.Reward.Amount .. " " .. quest.Reward.Currency .. "!")
end

function Quests:ClaimAll(player: Player)
	local total = 0
	for _, setId in Cfg.SetOrder do
		local set = ensure(player, setId)
		for i in set.List do
			local res = self:Claim(player, setId, i)
			if res.Success then
				total += 1
			end
		end
	end
	for _, setId in Cfg.SetOrder do
		if self:ClaimBonus(player, setId).Success then
			total += 1
		end
	end
	if total == 0 then
		return result(false, "Nothing to claim yet.")
	end
	return result(true, "Claimed " .. total .. " quest" .. (if total == 1 then "" else "s") .. "!")
end

function Quests:ClaimBonus(player: Player, setId: string)
	local bonus = Cfg.Sets[setId] and Cfg.Sets[setId].Bonus
	if not bonus then
		return result(false, "No bonus quest.")
	end
	local set = ensure(player, setId)
	if set.Bonus then
		return result(false, "Bonus already claimed.")
	end
	for _, entry in set.List do
		if not entry.Claimed then
			return result(false, "Claim every quest first.")
		end
	end
	DataService:Set(player, { "Quests", setId, "Bonus" }, true)
	grant(player, bonus.Reward, "QuestBonus_" .. setId)
	return result(true, "Bonus +" .. bonus.Reward.Amount .. "!")
end

function Quests:CompleteAll(player: Player): boolean
	if not DataService:IsLoaded(player) then
		return false
	end
	for _, setId in Cfg.SetOrder do
		local set = ensure(player, setId)
		for i, entry in set.List do
			local quest = Cfg.Find(setId, entry.Id)
			if quest and entry.Progress < quest.Goal then
				DataService:Set(player, { "Quests", setId, "List", i, "Progress" }, quest.Goal)
			end
		end
	end
	Analytics:Custom(player, "QuestsSkipBought")
	return true
end

function Quests:Handle(player: Player, action: unknown, setId: unknown, index: unknown)
	local now = os.clock()
	if now - (lastTry[player] or 0) < COOLDOWN then
		return result(false, "Slow down!")
	end
	lastTry[player] = now
	if not DataService:IsLoaded(player) then
		return result(false, "Your data is still loading.")
	end
	if action == "Opened" then
		Analytics:FunnelOnce(player, "Quests", 1, "Opened")
		return result(true, "")
	elseif action == "ClaimAll" then
		return self:ClaimAll(player)
	elseif action == "Bonus" then
		if typeof(setId) ~= "string" or not Cfg.Sets[setId] then
			return result(false, "Invalid quest.")
		end
		return self:ClaimBonus(player, setId)
	elseif action == "Claim" then
		if typeof(setId) ~= "string" or not Cfg.Sets[setId] or typeof(index) ~= "number" or index % 1 ~= 0 then
			return result(false, "Invalid quest.")
		end
		return self:Claim(player, setId, index)
	end
	return result(false, "Invalid action.")
end

function Quests:Init()
	for setId, pool in Cfg.Pools do
		if not Cfg.Sets[setId] then
			warn("[Quests] Pool " .. setId .. " has no set")
		end
		for _, q in pool do
			if not q.Goal or not q.Reward or not q.Track then
				warn("[Quests] Quest " .. tostring(q.Id) .. " is missing Goal/Reward/Track")
			end
		end
	end
	for setId, set in Cfg.Sets do
		if set.Count > Cfg.Window.VisibleRows - (if set.Bonus then 1 else 0) and not Cfg.Window.Scroll then
			warn("[Quests] " .. setId .. " has more rows than fit; set QuestsConfig.Window.Scroll = true and rebuild the frame")
		end
	end
	if Cfg.SkipProduct then
		Marketplace:RegisterProduct(Cfg.SkipProduct, function(player)
			return self:CompleteAll(player)
		end)
	end
end

function Quests:Start()
	DataService:OnProfileLoaded(function(player)
		for _, setId in Cfg.SetOrder do
			ensure(player, setId)
		end
	end)
	RemoteBank.Quests.OnServerInvoke = function(player, action, setId, index)
		return self:Handle(player, action, setId, index)
	end
	if game:GetService("RunService"):IsStudio() then
		local hook = Instance.new("BindableFunction")
		hook.Name = "QuestsDebugTrack"
		hook.OnInvoke = function(player, key, amount)
			self:Track(player, key, amount)
			return DataService:Get(player, "Quests")
		end
		hook.Parent = game:GetService("ServerStorage")
	end
	task.spawn(function()
		while true do
			task.wait(60)
			for _, player in Players:GetPlayers() do
				self:Track(player, "Playtime", 1)
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		lastTry[player] = nil
	end)
end

return Quests
```
