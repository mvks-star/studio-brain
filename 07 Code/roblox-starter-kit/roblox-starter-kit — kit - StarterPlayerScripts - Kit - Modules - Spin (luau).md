---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Spin.luau"
lines: 297
---
> Код из `rstudio-skills/roblox-starter-kit (ветка starter-kit-v0)/kit/StarterPlayerScripts/Kit/Modules/Spin.luau` (2026-11-20, 297 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local TweenService = game:GetService("TweenService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Config = require(Kit:WaitForChild("Config"))
local Format = require(Kit:WaitForChild("Format"))
local Path = require(Kit:WaitForChild("Path"))
local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
local PlayerData = require(script.Parent:WaitForChild("PlayerData"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local SETTLE = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local FOV_PUNCH = 20

local Spin = {}

local player = Players.LocalPlayer
local settings = Config.Spin
local rewards = settings.Rewards
local totalWeight = 0
for _, entry in rewards do
	totalWeight += entry.Weight
end

local playerGui: PlayerGui
local ui = {}
local spinning = false

local function notify(text: string)
	local ok = pcall(function()
		StarterGui:SetCore("SendNotification", { Title = "Spin", Text = text, Duration = 3 })
	end)
	if not ok then
		warn("[Spin] " .. text)
	end
end

local function rewardIcon(entry): string?
	if entry.Icon then
		return entry.Icon
	end
	for key in entry.Reward do
		local currency = Config.Currencies[key]
		if currency then
			return currency.Icon
		end
		local item = key == "Item" and Config.Shop[entry.Reward.Item]
		if item then
			return item.Icon
		end
	end
	return nil
end

local function setText(button: Instance?, name: string, text: string)
	local label = button and button:FindFirstChild(name)
	if label and label:IsA("TextLabel") then
		label.Text = text
		local double = label:FindFirstChild("Double")
		if double and double:IsA("TextLabel") then
			double.Text = text
		end
	end
end

local function fill()
	ui.Slices = {}
	for _, child in ui.Wheel:GetChildren() do
		local index = tonumber(child.Name)
		if index and child:IsA("GuiObject") then
			ui.Slices[index] = child
		end
	end
	if #ui.Slices ~= #rewards then
		warn("[Spin] Wheel has " .. #ui.Slices .. " slices, Config.Spin.Rewards has " .. #rewards)
	end
	for index, slice in ui.Slices do
		local entry = rewards[index]
		if entry then
			local amount = slice:FindFirstChild("Amount")
			local chance = slice:FindFirstChild("Percentage")
			local icon = slice:FindFirstChild("Icon")
			if amount then
				amount.Text = entry.Name or Format.Reward(entry.Reward)
			end
			if chance then
				chance.Text = string.format("%g%%", math.floor(entry.Weight / totalWeight * 1000 + 0.5) / 10)
			end
			local image = rewardIcon(entry)
			if icon and image then
				icon.Image = image
			end
		end
	end
end

local function showReward(entry)
	local text = entry.Name or Format.Reward(entry.Reward)
	local module = settings.RewardScreen and playerGui:FindFirstChild(settings.RewardScreen)
	if module and module:IsA("ModuleScript") then
		local state = "waiting"
		task.spawn(function()
			local ok, screen = pcall(require, module)
			if not ok or type(screen) ~= "table" or type(screen.Show) ~= "function" then
				warn("[Spin] RewardScreen failed: " .. tostring(screen))
				state = "failed"
				return
			end
			state = "shown"
			local shown, err = pcall(screen.Show, { icon = rewardIcon(entry), display = text })
			if not shown then
				warn("[Spin] RewardScreen.Show failed: " .. tostring(err))
			end
		end)
		local started = os.clock()
		while state == "waiting" and os.clock() - started < 2 do
			task.wait(0.1)
		end
		if state == "shown" then
			return
		end
		if state == "waiting" then
			warn("[Spin] RewardScreen did not load in 2 s")
		end
	end
	notify("You won " .. text .. "!")
end

local function animate(index: number)
	local wheel = ui.Wheel
	local count = math.max(#ui.Slices, 1)
	local step = 360 / count
	local base = wheel.Rotation
	local jitter = (math.random() - 0.5) * step * 0.6
	local target = -(index - 1) * step + jitter
	local final = base + (target - base) % 360 - 360 * math.random(8, 10)
	local camera = workspace.CurrentCamera
	local fov = camera.FieldOfView
	local spinInfo = TweenInfo.new(settings.Duration, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)

	if ui.Dim then
		ui.Dim.Visible = true
		ui.Dim.BackgroundTransparency = 1
		TweenService:Create(ui.Dim, spinInfo, { BackgroundTransparency = 0.2 }):Play()
	end
	TweenService:Create(camera, TweenInfo.new(settings.Duration, Enum.EasingStyle.Exponential), { FieldOfView = fov - FOV_PUNCH }):Play()

	local lastSlot = math.floor((wheel.Rotation + step / 2) / step)
	local wobble
	local connection = wheel:GetPropertyChangedSignal("Rotation"):Connect(function()
		local slot = math.floor((wheel.Rotation + step / 2) / step)
		if slot == lastSlot then
			return
		end
		lastSlot = slot
		Sfx:Play("Tick")
		if ui.Arrow then
			if wobble then
				wobble:Cancel()
			end
			ui.Arrow.Rotation = 20
			wobble = TweenService:Create(ui.Arrow, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Rotation = 0 })
			wobble:Play()
		end
	end)

	local tween = TweenService:Create(wheel, spinInfo, { Rotation = final })
	tween:Play()
	tween.Completed:Wait()
	connection:Disconnect()
	TweenService:Create(wheel, SETTLE, { Rotation = final - jitter }):Play()
	TweenService:Create(camera, TweenInfo.new(1, Enum.EasingStyle.Elastic), { FieldOfView = fov }):Play()
	Sfx:Play("Chosen")
	task.wait(0.3)
	if ui.Dim then
		TweenService:Create(ui.Dim, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
		task.delay(0.3, function()
			ui.Dim.Visible = false
		end)
	end
end

function Spin:Spin()
	if spinning or not ui.Wheel then
		return
	end
	spinning = true
	local result = RemoteBank.Spin:InvokeServer()
	if type(result) ~= "table" or not result.Success then
		Sfx:Play("Error")
		notify(if type(result) == "table" then result.Message else "Try again.")
		spinning = false
		return
	end
	local ok, err = pcall(animate, result.Index)
	if not ok then
		warn("[Spin] Animation failed: " .. tostring(err))
	end
	showReward(rewards[result.Index])
	spinning = false
end

local function refreshInfo()
	local count = PlayerData:Get({ "Currencies", settings.Currency }, 0)
	setText(ui.SpinButton, "Title", string.format("Spin (x%d)", count))
	if count > 0 then
		setText(ui.SpinButton, "Info", "Click to spin!")
	else
		local nextFree = PlayerData:Get({ "Spin", "NextFree" }, 0)
		setText(ui.SpinButton, "Info", "Free in " .. Format.Time(nextFree - workspace:GetServerTimeNow()))
	end
end

local function refreshBadges()
	local count = PlayerData:Get({ "Currencies", settings.Currency }, 0)
	for _, child in playerGui:GetDescendants() do
		if child:IsA("GuiObject") and child:GetAttribute("BadgeFor") == settings.Currency then
			child.Visible = count > 0
		end
	end
end

local function build(window: GuiObject)
	if window:GetAttribute("KitSpinBuilt") then
		return
	end
	local wheel = Path.Find(window, settings.Wheel)
	if not wheel or not wheel:IsA("GuiObject") then
		warn("[Spin] " .. window.Name .. " has no wheel " .. tostring(settings.Wheel))
		return
	end
	window:SetAttribute("KitSpinBuilt", true)
	ui.Window = window
	ui.Wheel = wheel
	ui.Arrow = Path.Find(window, settings.Arrow)
	ui.Dim = Path.Find(window, settings.Dim)
	ui.SpinButton = Path.Find(window, settings.SpinButton)
	fill()

	if ui.SpinButton and ui.SpinButton:IsA("GuiButton") then
		Path.OnPress(ui.SpinButton, function()
			Spin:Spin()
		end)
	end
	for buttonPath, productKey in settings.Products do
		local button = Path.Find(window, buttonPath)
		local product = Config.Products[productKey]
		if button and button:IsA("GuiButton") and product then
			Path.OnPress(button, function()
				if spinning then
					return
				end
				if product.Id == 0 then
					notify("Coming soon!")
					return
				end
				MarketplaceService:PromptProductPurchase(player, product.Id)
			end)
		elseif not button then
			warn("[Spin] Button " .. buttonPath .. " not found")
		end
	end
	refreshInfo()
end

function Spin:Start()
	playerGui = player:WaitForChild("PlayerGui")
	for _, child in playerGui:GetDescendants() do
		if child.Name == settings.Window and child:IsA("GuiObject") then
			build(child)
		end
	end
	playerGui.DescendantAdded:Connect(function(child)
		if child.Name == settings.Window and child:IsA("GuiObject") then
			task.defer(build, child)
		end
	end)
	PlayerData:Watch({ "Currencies", settings.Currency }, function()
		refreshBadges()
		if ui.Wheel then
			refreshInfo()
		end
	end)
	task.spawn(function()
		while true do
			task.wait(1)
			if ui.Wheel and ui.Window and ui.Window.Visible then
				refreshInfo()
			end
		end
	end)
end

return Spin
```
