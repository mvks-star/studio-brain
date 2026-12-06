---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Hud.luau"
lines: 326
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Hud.luau` (2026-12-06, 62ff3a5, 326 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MarketplaceService = game:GetService("MarketplaceService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Format = require(Kit:WaitForChild("Format"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))

local SECONDS_PER_DAY = 86400
local SocialConfig = if Kit:FindFirstChild("SocialConfig") then require(Kit.SocialConfig) else nil
local SOCIAL_WINDOW = if SocialConfig then SocialConfig.Window or "SocialRewards" else "SocialRewards"

local Hud = {}

local UIKit
local gui
local windows = {}
local toast

local function sorted(map, field: string?)
	local list = {}
	for id, info in map do
		table.insert(list, { Id = id, Info = info })
	end
	table.sort(list, function(a, b)
		local x = field and a.Info[field] or 0
		local y = field and b.Info[field] or 0
		if x == y then
			return a.Id < b.Id
		end
		return x < y
	end)
	return list
end

function Hud:Notify(message: string, color: Color3?)
	if not toast then
		return
	end
	toast.Text = message
	toast.TextColor3 = color or Color3.new(1, 1, 1)
	toast.Visible = true
	local stamp = os.clock()
	toast:SetAttribute("Stamp", stamp)
	task.delay(2.5, function()
		if toast:GetAttribute("Stamp") == stamp then
			toast.Visible = false
		end
	end)
end

function Hud:Open(name: string)
	for windowName, panel in windows do
		panel.Frame.Visible = windowName == name and not panel.Frame.Visible
	end
end

local function report(result)
	if type(result) ~= "table" then
		warn("[Hud] Bad server reply")
		return
	end
	Hud:Notify(result.Message or "", if result.Success then Color3.fromRGB(120, 255, 120) else Color3.fromRGB(255, 110, 110))
end

local function window(name: string, title: string, color: string)
	local panel = UIKit.Panel({ Name = name, Title = title, Color = color, Size = UDim2.fromScale(0.5, 0.6), Parent = gui })
	panel.Frame.Visible = false
	if panel.Close then
		panel.Close.Activated:Connect(function()
			panel.Frame.Visible = false
		end)
	end
	windows[name] = panel
	return panel
end

local function buildCurrencies()
	local holder = UIKit.new("Frame", { Name = "Currencies", Size = UDim2.fromScale(0.22, 0.14), Position = UDim2.fromScale(0.01, 0.3), AnchorPoint = Vector2.new(0, 0.5), Parent = gui })
	UIKit.new("UIListLayout", { Padding = UDim.new(0.08, 0), SortOrder = Enum.SortOrder.LayoutOrder, Parent = holder })
	for index, id in Config.CurrencyOrder do
		local info = Config.Currencies[id]
		local pill = UIKit.Pill({ Name = id, Text = "0", Color = "Secondary", Size = UDim2.fromScale(1, 0.45), LayoutOrder = index, Parent = holder })
		UIKit.new("ImageLabel", { Name = "Icon", Image = info.Icon, Size = UDim2.fromScale(1.2, 1.2), SizeConstraint = Enum.SizeConstraint.RelativeYY, Position = UDim2.fromScale(0, 0.5), AnchorPoint = Vector2.new(0.35, 0.5), ZIndex = 6, Parent = pill })
		local label = pill:FindFirstChild("Title")
		PlayerData:Watch({ "Currencies", id }, function(value)
			if label then
				label.Text = Format.Number(value)
			end
		end)
	end
end

local function buildButtons()
	local holder = UIKit.new("Frame", { Name = "Buttons", Size = UDim2.fromScale(0.3, 0.13), Position = UDim2.fromScale(0.99, 0.97), AnchorPoint = Vector2.new(1, 1), Parent = gui })
	UIKit.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Right, Padding = UDim.new(0.03, 0), SortOrder = Enum.SortOrder.LayoutOrder, Parent = holder })
	local buttons = {}
	local specs = {
		Shop = { "Shop", "Shop", "$", "Primary" },
		Daily = { "Daily", "Daily", "D", "Premium" },
		Gifts = { "Gifts", "Gifts", "G", "Info" },
		Codes = { "Codes", "Codes", "#", "Secondary" },
		Social = { SOCIAL_WINDOW, "Rewards", "+", "Primary" },
	}
	for index, id in Config.HudButtons or { "Shop", "Daily", "Gifts", "Codes" } do
		local spec = specs[id]
		if not spec then
			warn("[Hud] Unknown HudButtons entry " .. tostring(id))
			continue
		end
		local tile = UIKit.HUDTile({ Name = if id == "Social" then "SocialTile" else spec[1], Text = spec[2], Glyph = spec[3], Color = spec[4], Size = UDim2.fromScale(1, 1), LayoutOrder = index, Parent = holder })
		tile.Activated:Connect(function()
			Hud:Open(spec[1])
		end)
		buttons[spec[1]] = tile
	end
	return buttons
end

local function buildShop()
	local panel = window("Shop", "Shop", "Header")
	local grid = UIKit.ScrollGrid({ Name = "Items", Columns = 3, CellAspect = 0.8, Size = UDim2.fromScale(0.94, 0.62), Position = UDim2.fromScale(0.5, 0.36), Parent = panel.Body })
	for index, entry in sorted(Config.Shop, "Order") do
		local item = entry.Info
		local card = UIKit.Card({ Name = entry.Id, Title = item.Name, Image = item.Icon, LayoutOrder = index, Parent = grid })
		local buy = UIKit.Button({ Name = "Buy", Text = Format.Number(item.Price) .. " " .. Config.Currencies[item.Currency].Name, Color = "Primary", Size = UDim2.fromScale(0.9, 0.2), Position = UDim2.fromScale(0.5, 1.02), AnchorPoint = Vector2.new(0.5, 1), ZIndex = 9, Studs = false, Parent = card })
		buy.Activated:Connect(function()
			report(RemoteBank.BuyItem:InvokeServer(entry.Id))
		end)
		PlayerData:Watch({ "Owned", entry.Id }, function(owned)
			UIKit.SetEnabled(buy, owned ~= true, "Primary")
			local title = buy:FindFirstChild("Title")
			if title and owned then
				title.Text = "OWNED"
			end
		end)
	end

	local products = UIKit.new("Frame", { Name = "Products", Size = UDim2.fromScale(0.94, 0.22), Position = UDim2.fromScale(0.5, 0.97), AnchorPoint = Vector2.new(0.5, 1), Parent = panel.Body })
	UIKit.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0.02, 0), SortOrder = Enum.SortOrder.LayoutOrder, Parent = products })
	local index = 0
	for _, entry in sorted(Config.Products) do
		local info = entry.Info
		if info.Reward then
			index += 1
			local button = UIKit.Button({ Name = entry.Id, Text = info.Name, Subtext = if info.Id == 0 then "SOON" else "R$", Color = "Premium", Size = UDim2.fromScale(0.3, 1), LayoutOrder = index, Studs = false, Parent = products })
			button.Activated:Connect(function()
				if info.Id ~= 0 then
					MarketplaceService:PromptProductPurchase(Players.LocalPlayer, info.Id)
				end
			end)
		end
	end
end

local function buildDaily(tile)
	local panel = window("Daily", "Daily Reward", "Header")
	local days = Config.Daily.Days
	local row = UIKit.new("Frame", { Name = "Days", Size = UDim2.fromScale(0.94, 0.45), Position = UDim2.fromScale(0.5, 0.35), Parent = panel.Body })
	UIKit.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0.01, 0), SortOrder = Enum.SortOrder.LayoutOrder, Parent = row })
	local cells = {}
	for day, reward in days do
		local cell = UIKit.Inset({ Name = "Day" .. day, Style = "Dark", Size = UDim2.fromScale(1 / #days - 0.012, 1), LayoutOrder = day, Parent = row })
		UIKit.Text({ Name = "Day", Text = "Day " .. day, Size = UDim2.fromScale(0.9, 0.25), Position = UDim2.fromScale(0.5, 0.18), Max = 22, Parent = cell })
		UIKit.Text({ Name = "Reward", Text = Format.Reward(reward), Size = UDim2.fromScale(0.9, 0.5), Position = UDim2.fromScale(0.5, 0.62), Max = 20, Parent = cell })
		cells[day] = cell
	end
	local claim = UIKit.Button({ Name = "Claim", Text = "CLAIM", Color = "Primary", Size = UDim2.fromScale(0.4, 0.2), Position = UDim2.fromScale(0.5, 0.8), Parent = panel.Body })
	claim.Activated:Connect(function()
		report(RemoteBank.ClaimDaily:InvokeServer())
	end)

	local badge = UIKit.Badge({ Parent = tile })
	local function refresh()
		local today = math.floor(os.time() / SECONDS_PER_DAY)
		local ready = today > PlayerData:Get({ "Daily", "LastClaimDay" }, 0)
		local current = PlayerData:Get({ "Daily", "Day" }, 1)
		badge.Visible = ready
		UIKit.SetEnabled(claim, ready, "Primary")
		for day, cell in cells do
			cell.BackgroundTransparency = if day == current then 0 else 0.4
		end
	end
	PlayerData:Watch({ "Daily" }, refresh)
	task.spawn(function()
		while true do
			task.wait(30)
			refresh()
		end
	end)
end

local function buildGifts(tile)
	local panel = window("Gifts", "Gifts", "Header")
	local player = Players.LocalPlayer
	local list = UIKit.new("Frame", { Name = "List", Size = UDim2.fromScale(0.94, 0.85), Position = UDim2.fromScale(0.5, 0.5), Parent = panel.Body })
	UIKit.new("UIListLayout", { Padding = UDim.new(0.02, 0), SortOrder = Enum.SortOrder.LayoutOrder, Parent = list })
	local rows = {}
	for index, entry in Config.Playtime do
		local row = UIKit.Inset({ Name = entry.Id, Style = "Dark", Size = UDim2.fromScale(1, 1 / #Config.Playtime - 0.02), LayoutOrder = index, Parent = list })
		UIKit.Text({ Name = "Reward", Text = Format.Reward(entry.Reward), AlignX = "Left", Size = UDim2.fromScale(0.6, 0.7), Position = UDim2.fromScale(0.04, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = 24, Parent = row })
		local button = UIKit.Button({ Name = "Claim", Text = "", Color = "Primary", Size = UDim2.fromScale(0.3, 0.8), Position = UDim2.fromScale(0.97, 0.5), AnchorPoint = Vector2.new(1, 0.5), Studs = false, Parent = row })
		button.Activated:Connect(function()
			report(RemoteBank.ClaimPlaytime:InvokeServer(entry.Id))
		end)
		rows[entry.Id] = { Entry = entry, Button = button }
	end
	local badge = UIKit.Badge({ Parent = tile })
	task.spawn(function()
		while true do
			local start = player:GetAttribute("PlaytimeStart")
			local claimed = {}
			for id in string.gmatch(player:GetAttribute("PlaytimeClaimed") or "", "[^,]+") do
				claimed[id] = true
			end
			local anyReady = false
			for id, row in rows do
				local left = if start then math.max(0, math.ceil(row.Entry.Time - (workspace:GetServerTimeNow() - start))) else row.Entry.Time
				local title = row.Button:FindFirstChild("Title")
				if claimed[id] then
					UIKit.SetEnabled(row.Button, false, "Primary")
					if title then
						title.Text = "CLAIMED"
					end
				elseif left > 0 then
					UIKit.SetEnabled(row.Button, false, "Primary")
					if title then
						title.Text = string.format("%d:%02d", left // 60, left % 60)
					end
				else
					anyReady = true
					UIKit.SetEnabled(row.Button, true, "Primary")
					if title then
						title.Text = "CLAIM"
					end
				end
			end
			badge.Visible = anyReady
			task.wait(1)
		end
	end)
end

local function buildCodes()
	local panel = window("Codes", "Codes", "Header")
	local box = UIKit.new("TextBox", { Name = "Input", PlaceholderText = "Enter code", Text = "", ClearTextOnFocus = false, TextScaled = true, BackgroundTransparency = 0, BackgroundColor3 = Color3.fromRGB(30, 30, 40), TextColor3 = Color3.new(1, 1, 1), Size = UDim2.fromScale(0.8, 0.25), Position = UDim2.fromScale(0.5, 0.35), Parent = panel.Body })
	UIKit.Corner(box, "Button")
	local redeem = UIKit.Button({ Name = "Redeem", Text = "REDEEM", Color = "Primary", Size = UDim2.fromScale(0.4, 0.22), Position = UDim2.fromScale(0.5, 0.72), Parent = panel.Body })
	redeem.Activated:Connect(function()
		report(RemoteBank.RedeemCode:InvokeServer(box.Text))
	end)
end

local function buildSocial()
	if not SocialConfig then
		warn("[Hud] Kit.SocialConfig missing, no social window")
		return
	end
	local panel = window(SOCIAL_WINDOW, "Free Rewards", "Header")
	local list = UIKit.new("Frame", { Name = "List", Size = UDim2.fromScale(0.94, 0.85), Position = UDim2.fromScale(0.5, 0.5), Parent = panel.Body })
	UIKit.new("UIListLayout", { Padding = UDim.new(0.02, 0), SortOrder = Enum.SortOrder.LayoutOrder, Parent = list })
	local actions = SocialConfig.Sorted()
	for index, entry in actions do
		local row = UIKit.Inset({ Name = entry.Id .. "Row", Style = "Dark", Size = UDim2.fromScale(1, 1 / math.max(#actions, 4) - 0.02), LayoutOrder = index, Parent = list })
		UIKit.Text({ Name = "Label", Text = entry.Info.Name, AlignX = "Left", Size = UDim2.fromScale(0.6, 0.7), Position = UDim2.fromScale(0.04, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = 24, Parent = row })
		local button = UIKit.Button({ Name = entry.Id, Text = "", Color = "Primary", Size = UDim2.fromScale(0.32, 0.8), Position = UDim2.fromScale(0.97, 0.5), AnchorPoint = Vector2.new(1, 0.5), Studs = false, Parent = row })
		UIKit.Text({ Name = "Reward", Text = "", Size = UDim2.fromScale(0.9, 0.7), Position = UDim2.fromScale(0.5, 0.5), Max = 22, ZIndex = 12, Parent = button })
		local done = UIKit.Text({ Name = "Done", Text = "DONE", Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(0.5, 0.5), Max = 22, ZIndex = 13, Parent = button })
		done.BackgroundTransparency = 0.2
		done.BackgroundColor3 = Color3.fromRGB(40, 120, 60)
		done.Visible = false
	end
end

function Hud:Start()
	if not Config.KitHud then
		return
	end
	local modules = ReplicatedStorage:WaitForChild("Modules", 10)
	local module = modules and modules:WaitForChild("UIKit", 10)
	if not module then
		warn("[Hud] ReplicatedStorage.Modules.UIKit is missing, HUD not built")
		return
	end
	UIKit = require(module)

	gui = UIKit.new("ScreenGui", { Name = "KitHud", ResetOnSpawn = false, IgnoreGuiInset = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling })
	toast = UIKit.Text({ Name = "Toast", Text = "", Size = UDim2.fromScale(0.5, 0.05), Position = UDim2.fromScale(0.5, 0.82), Max = 30, ZIndex = 50, Parent = gui })
	toast.Visible = false

	buildCurrencies()
	local buttons = buildButtons()
	if buttons.Shop then
		buildShop()
	end
	if buttons.Daily then
		buildDaily(buttons.Daily)
	end
	if buttons.Gifts then
		buildGifts(buttons.Gifts)
	end
	if buttons.Codes then
		buildCodes()
	end
	if buttons[SOCIAL_WINDOW] then
		buildSocial()
	end

	RemoteBank.Notify.OnClientEvent:Connect(function(message)
		if type(message) == "string" then
			Hud:Notify(message)
		end
	end)

	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	for _, panel in windows do
		pcall(UIKit.WithVisible, panel.Frame, function()
			UIKit.FinalizeStuds(panel.Frame)
		end)
	end
end

return Hud
```
