---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Marketplace.luau"
lines: 183
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/ServerScriptService/Kit/Services/Marketplace.luau` (2026-11-20, 183 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Kit"):WaitForChild("Config"))
local DataService = require(script.Parent.DataService)
local Economy = require(script.Parent.Economy)
local Analytics = require(script.Parent.Analytics)

local MAX_PURCHASE_IDS = 100
local RECEIPT_WAIT = 15

type Handler = (player: Player, receipt: any) -> boolean

local Marketplace = {}

local handlers: { [number]: Handler } = {}
local productKeys: { [number]: string } = {}
local changedCallbacks = {}

local function passIds(key: string): { number }
	local ids = Config.Gamepasses[key]
	if not ids then
		warn("[Marketplace] Unknown gamepass " .. tostring(key))
		return {}
	end
	return ids
end

local function setPass(player: Player, key: string, owned: boolean)
	local was = DataService:Get(player, { "Passes", key }) == true
	if was == owned then
		return
	end
	DataService:Set(player, { "Passes", key }, if owned then true else nil)
	for _, callback in changedCallbacks do
		task.spawn(callback, player, key, owned)
	end
end

local function checkPass(player: Player, key: string)
	local ids = passIds(key)
	local anyChecked = false
	for _, id in ids do
		if id ~= 0 then
			local ok, owned = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, player.UserId, id)
			if not ok then
				warn("[Marketplace] UserOwnsGamePassAsync failed for " .. key .. ": " .. tostring(owned))
				return
			end
			anyChecked = true
			if owned then
				setPass(player, key, true)
				return
			end
		end
	end
	if anyChecked then
		setPass(player, key, false)
	end
end

function Marketplace:Owns(player: Player, key: string): boolean
	return DataService:Get(player, { "Passes", key }) == true
end

function Marketplace:OnGamepassChanged(callback: (player: Player, key: string, owned: boolean) -> ())
	table.insert(changedCallbacks, callback)
end

function Marketplace:PromptGamepass(player: Player, key: string)
	local id = passIds(key)[1]
	if not id or id == 0 then
		warn("[Marketplace] Gamepass " .. key .. " has no id yet")
		return
	end
	MarketplaceService:PromptGamePassPurchase(player, id)
end

function Marketplace:RegisterProduct(key: string, handler: Handler)
	local info = Config.Products[key]
	if not info then
		warn("[Marketplace] Unknown product " .. tostring(key))
		return
	end
	if info.Id == 0 then
		return
	end
	if handlers[info.Id] then
		warn("[Marketplace] Product " .. key .. " handler replaced")
	end
	handlers[info.Id] = handler
	productKeys[info.Id] = key
end

function Marketplace:PromptProduct(player: Player, key: string)
	local info = Config.Products[key]
	if not info or info.Id == 0 then
		warn("[Marketplace] Product " .. tostring(key) .. " has no id yet")
		return
	end
	MarketplaceService:PromptProductPurchase(player, info.Id)
end

local function processReceipt(receipt): Enum.ProductPurchaseDecision
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	if not player then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local profile = DataService:WaitForProfile(player, RECEIPT_WAIT)
	if not profile or not profile:IsActive() then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end

	local purchaseId = tostring(receipt.PurchaseId)
	if table.find(profile.Data.PurchaseIds, purchaseId) then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end

	local handler = handlers[receipt.ProductId]
	if not handler then
		warn("[Marketplace] No handler for product " .. tostring(receipt.ProductId) .. ", will retry later")
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end

	local ok, granted = pcall(handler, player, receipt)
	if not ok then
		warn("[Marketplace] Handler failed for " .. tostring(productKeys[receipt.ProductId]) .. ": " .. tostring(granted))
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	if not granted then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end

	DataService:Insert(player, { "PurchaseIds" }, purchaseId)
	while #profile.Data.PurchaseIds > MAX_PURCHASE_IDS do
		DataService:Remove(player, { "PurchaseIds" }, 1)
	end
	DataService:Save(player)

	if receipt.ProductPurchaseChannel == Enum.ProductPurchaseChannel.AdReward then
		Analytics:Custom(player, "AdRewarded_" .. tostring(productKeys[receipt.ProductId]))
	end
	return Enum.ProductPurchaseDecision.PurchaseGranted
end

function Marketplace:Init()
	for key, info in Config.Products do
		if info.Reward then
			self:RegisterProduct(key, function(player)
				return Economy:Grant(player, info.Reward, "IAP", key)
			end)
		elseif info.Donation then
			self:RegisterProduct(key, function(player)
				Analytics:Custom(player, "Donation_" .. key)
				return true
			end)
		end
	end
end

function Marketplace:Start()
	MarketplaceService.ProcessReceipt = processReceipt

	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, passId, purchased)
		if not purchased then
			return
		end
		for key, ids in Config.Gamepasses do
			if table.find(ids, passId) then
				setPass(player, key, true)
			end
		end
	end)

	DataService:OnProfileLoaded(function(player)
		for key in Config.Gamepasses do
			task.spawn(checkPass, player, key)
		end
	end)
end

return Marketplace
```
