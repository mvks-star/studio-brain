---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Shop.luau"
lines: 67
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Shop.luau` (2026-11-20, 67 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)

local COOLDOWN = 0.3

local Shop = {}

local lastTry: { [Player]: number } = {}

local function fail(message: string)
	return { Success = false, Message = message }
end

function Shop:Buy(player: Player, itemId: unknown)
	local now = os.clock()
	if now - (lastTry[player] or 0) < COOLDOWN then
		return fail("Slow down!")
	end
	lastTry[player] = now

	if typeof(itemId) ~= "string" then
		return fail("Invalid item.")
	end
	local item = Config.Shop[itemId]
	if not item then
		return fail("Invalid item.")
	end
	if not DataService:IsLoaded(player) then
		return fail("Your data is still loading.")
	end
	if Economy:Owns(player, itemId) then
		return fail("You already own " .. item.Name .. ".")
	end
	if not Economy:Spend(player, item.Currency, item.Price, "Shop", itemId) then
		return fail("Not enough " .. Config.Currencies[item.Currency].Name .. ".")
	end
	if not Economy:GiveItem(player, itemId) then
		Economy:Add(player, item.Currency, item.Price, "Shop", "Refund_" .. itemId)
		return fail("Something went wrong. You were refunded.")
	end
	return { Success = true, Message = "You bought " .. item.Name .. "!" }
end

function Shop:Init()
	for id, item in Config.Shop do
		if not Config.Currencies[item.Currency] then
			warn("[Shop] Item " .. id .. " uses unknown currency " .. tostring(item.Currency))
		end
	end
end

function Shop:Start()
	RemoteBank.BuyItem.OnServerInvoke = function(player, itemId)
		return self:Buy(player, itemId)
	end
	Players.PlayerRemoving:Connect(function(player)
		lastTry[player] = nil
	end)
end

return Shop
```
