---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Economy.luau"
lines: 136
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Economy.luau` (2026-12-06, 62ff3a5, 136 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Kit"):WaitForChild("Config"))
local DataService = require(script.Parent.DataService)
local Analytics = require(script.Parent.Analytics)

local Economy = {}

local friends: { [Player]: { [Player]: boolean } } = {}

local function validAmount(amount): boolean
	return typeof(amount) == "number" and amount == amount and amount > 0 and amount < math.huge
end

function Economy:Get(player: Player, currency: string): number
	return tonumber(DataService:Get(player, { "Currencies", currency }, 0)) or 0
end

function Economy:Add(player: Player, currency: string, amount: number, transactionType: string?, sku: string?, useBonus: boolean?)
	if not Config.Currencies[currency] then
		warn("[Economy] Unknown currency " .. tostring(currency))
		return nil
	end
	if not validAmount(amount) then
		warn("[Economy] Bad amount " .. tostring(amount) .. " for " .. currency)
		return nil
	end
	if useBonus then
		amount = math.floor(amount * self:GetMultiplier(player))
	end
	local balance = DataService:Increment(player, { "Currencies", currency }, amount)
	if not balance then
		return nil
	end
	Analytics:Economy(player, Enum.AnalyticsEconomyFlowType.Source, currency, amount, balance, transactionType or "Gameplay", sku)
	return balance
end

function Economy:Spend(player: Player, currency: string, amount: number, transactionType: string?, sku: string?): boolean
	if not Config.Currencies[currency] then
		warn("[Economy] Unknown currency " .. tostring(currency))
		return false
	end
	if not validAmount(amount) then
		return false
	end
	local current = self:Get(player, currency)
	if current < amount then
		return false
	end
	local balance = current - amount
	if not DataService:Set(player, { "Currencies", currency }, balance) then
		return false
	end
	Analytics:Economy(player, Enum.AnalyticsEconomyFlowType.Sink, currency, amount, balance, transactionType or "Shop", sku)
	return true
end

function Economy:Owns(player: Player, itemId: string): boolean
	return DataService:Get(player, { "Owned", itemId }) == true
end

function Economy:GiveItem(player: Player, itemId: string): boolean
	if not Config.Shop[itemId] then
		warn("[Economy] Unknown item " .. tostring(itemId))
		return false
	end
	return DataService:Set(player, { "Owned", itemId }, true)
end

function Economy:Grant(player: Player, reward, transactionType: string?, sku: string?): boolean
	if type(reward) ~= "table" then
		warn("[Economy] Reward must be a table")
		return false
	end
	if not DataService:IsLoaded(player) then
		return false
	end
	local ok = true
	for key, value in reward do
		if Config.Currencies[key] then
			ok = self:Add(player, key, value, transactionType, sku) ~= nil and ok
		elseif key == "Item" then
			ok = self:GiveItem(player, value) and ok
		end
	end
	return ok
end

function Economy:GetFriendCount(player: Player): number
	local count = 0
	for _ in friends[player] or {} do
		count += 1
	end
	return count
end

function Economy:GetMultiplier(player: Player): number
	local bonus = Config.FriendBonus
	local boost = tonumber(workspace:GetAttribute("ServerBoost")) or 1
	return (1 + math.min(self:GetFriendCount(player) * bonus.PerFriend, bonus.Max)) * math.max(boost, 1)
end

local function onPlayerAdded(player: Player)
	friends[player] = friends[player] or {}
	for _, other in Players:GetPlayers() do
		if other ~= player then
			local ok, isFriend = pcall(player.IsFriendsWith, player, other.UserId)
			if not ok then
				warn("[Economy] IsFriendsWith failed: " .. tostring(isFriend))
			elseif isFriend and friends[player] and friends[other] then
				friends[player][other] = true
				friends[other][player] = true
			end
		end
	end
end

function Economy:Start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(function(player)
		for other in friends[player] or {} do
			if friends[other] then
				friends[other][player] = nil
			end
		end
		friends[player] = nil
	end)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

return Economy
```
