---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Inventory.luau"
lines: 209
---
> Код из `rstudio-skills/roblox-starter-kit/kit/ServerScriptService/Kit/Services/Inventory.luau` (2026-12-06, 62ff3a5, 209 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("InventoryConfig"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)

local COOLDOWN = 0.15

local Inventory = {}

local lastTry: { [Player]: number } = {}

local function result(ok: boolean, message: string)
	return { Success = ok, Message = message }
end

local function data(player: Player)
	return DataService:Get(player, "Inventory")
end

function Inventory:Count(player: Player): number
	local inv = data(player)
	local n = 0
	for _ in (inv and inv.Items or {}) do
		n += 1
	end
	return n
end

function Inventory:GetItem(player: Player, uid: string)
	local inv = data(player)
	return inv and inv.Items[uid] or nil
end

function Inventory:IsEquipped(player: Player, uid: string): boolean
	local inv = data(player)
	return inv ~= nil and inv.Equipped[uid] == true
end

function Inventory:Equipped(player: Player, category: string?): { string }
	local inv = data(player)
	local list = {}
	if not inv then
		return list
	end
	for uid in inv.Equipped do
		local entry = inv.Items[uid]
		local item = entry and Cfg.Items[entry.Id]
		if item and (category == nil or item.Category == category) then
			table.insert(list, uid)
		end
	end
	return list
end

function Inventory:Multiplier(player: Player, stat: string): number
	local inv = data(player)
	local total = 1
	for _, uid in self:Equipped(player) do
		local item = Cfg.Items[inv.Items[uid].Id]
		total *= item.Stats[stat] or 1
	end
	return total
end

function Inventory:Give(player: Player, itemId: string): string?
	local inv = data(player)
	if not inv or not Cfg.Items[itemId] then
		warn("[Inventory] Give failed: " .. tostring(itemId))
		return nil
	end
	if self:Count(player) >= Cfg.MaxSlots then
		return nil
	end
	local uid = "i" .. tostring(inv.Next)
	DataService:Set(player, { "Inventory", "Next" }, inv.Next + 1)
	DataService:Set(player, { "Inventory", "Items", uid }, { Id = itemId, At = os.time() })
	return uid
end

function Inventory:Unequip(player: Player, uid: string): boolean
	if not self:IsEquipped(player, uid) then
		return false
	end
	return DataService:Set(player, { "Inventory", "Equipped", uid }, nil)
end

function Inventory:Equip(player: Player, uid: string)
	local entry = self:GetItem(player, uid)
	local item = entry and Cfg.Items[entry.Id]
	if not item then
		return result(false, "Item not found.")
	end
	if self:IsEquipped(player, uid) then
		return result(false, item.Name .. " is already equipped.")
	end
	local category = Cfg.Category(item.Category)
	local equipped = self:Equipped(player, item.Category)
	if category and #equipped >= category.MaxEquipped then
		if category.MaxEquipped == 1 then
			self:Unequip(player, equipped[1])
		else
			return result(false, "Max " .. category.MaxEquipped .. " " .. string.lower(category.Name) .. " equipped.")
		end
	end
	DataService:Set(player, { "Inventory", "Equipped", uid }, true)
	return result(true, item.Name .. " equipped!")
end

function Inventory:UnequipAll(player: Player, category: string?)
	for _, uid in self:Equipped(player, category) do
		self:Unequip(player, uid)
	end
	return result(true, "Unequipped all.")
end

function Inventory:EquipBest(player: Player, category: string?)
	local inv = data(player)
	if not inv then
		return result(false, "Your data is still loading.")
	end
	for _, cat in Cfg.Categories do
		if category == nil or cat.Id == category then
			local list = {}
			for uid, entry in inv.Items do
				local item = Cfg.Items[entry.Id]
				if item and item.Category == cat.Id then
					table.insert(list, { Uid = uid, Score = Cfg.Score(entry.Id) })
				end
			end
			table.sort(list, function(a, b)
				if a.Score == b.Score then
					return a.Uid < b.Uid
				end
				return a.Score > b.Score
			end)
			self:UnequipAll(player, cat.Id)
			local seen = {}
			local count = 0
			for _, row in list do
				if count >= cat.MaxEquipped then
					break
				end
				local id = inv.Items[row.Uid].Id
				if cat.MaxEquipped == 1 or not seen[id] then
					seen[id] = true
					DataService:Set(player, { "Inventory", "Equipped", row.Uid }, true)
					count += 1
				end
			end
		end
	end
	return result(true, "Equipped your best items!")
end

local ACTIONS = {
	Equip = function(self, player, arg)
		return self:Equip(player, arg)
	end,
}

function Inventory:Handle(player: Player, action: unknown, arg: unknown)
	local now = os.clock()
	if now - (lastTry[player] or 0) < COOLDOWN then
		return result(false, "Slow down!")
	end
	lastTry[player] = now
	if typeof(action) ~= "string" or not ACTIONS[action] then
		return result(false, "Invalid action.")
	end
	if arg ~= nil and (typeof(arg) ~= "string" or #arg > 32) then
		return result(false, "Invalid item.")
	end
	if not DataService:IsLoaded(player) or not data(player) then
		return result(false, "Your data is still loading.")
	end
	return ACTIONS[action](self, player, arg)
end

function Inventory:Init()
	for id, item in Cfg.Items do
		if not Cfg.Category(item.Category) then
			warn("[Inventory] Item " .. id .. " uses unknown category " .. tostring(item.Category))
		end
	end
end

function Inventory:Start()
	DataService:OnProfileLoaded(function(player)
		if DataService:Get(player, "Inventory") == nil then
			DataService:Set(player, "Inventory", { Items = {}, Equipped = {}, Next = 1 })
			for _, id in Cfg.Starter do
				self:Give(player, id)
			end
			self:EquipBest(player)
		end
	end)
	RemoteBank.Inventory.OnServerInvoke = function(player, action, arg)
		return self:Handle(player, action, arg)
	end
	Players.PlayerRemoving:Connect(function(player)
		lastTry[player] = nil
	end)
end

return Inventory
```
