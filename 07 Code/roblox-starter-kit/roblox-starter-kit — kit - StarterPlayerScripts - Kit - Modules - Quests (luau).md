---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Quests.luau"
lines: 353
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Quests.luau` (2026-12-06, 62ff3a5, 353 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local MarketplaceService = game:GetService("MarketplaceService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("QuestsConfig"))
local Config = require(Kit:WaitForChild("Config"))

local Quests = {}

local LISTS = { Daily = "DailyQuests", Weekly = "WeeklyQuests" }
local TABS = { Daily = "DailyBtn", Weekly = "WeeklyBtn" }
local TIMERS = { Daily = "DailyTimer", Weekly = "WeeklyTimer" }
local ROW_H, ROW_GAP, TOP_PAD = 0.28, 0.04, 0.045

local pulses: { [Instance]: Tween } = {}

local function clock(seconds: number, days: boolean): string
	seconds = math.max(0, math.floor(seconds))
	local d = math.floor(seconds / 86400)
	local h = math.floor(seconds % 86400 / 3600)
	local m = math.floor(seconds % 3600 / 60)
	local s = seconds % 60
	if days then
		return string.format("%02d:%02d:%02d:%02d", d, h, m, s)
	end
	return string.format("%02d:%02d:%02d", h + d * 24, m, s)
end

local function warning(target: Instance?, on: boolean)
	local badge = target and target:FindFirstChild("Warning")
	if not badge then
		return
	end
	local scale = badge:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	scale.Parent = badge
	if on then
		if pulses[badge] then
			return
		end
		badge.Visible = true
		scale.Scale = 1
		local tween = TweenService:Create(scale, TweenInfo.new(0.45, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.15 })
		pulses[badge] = tween
		tween:Play()
	else
		if pulses[badge] then
			pulses[badge]:Cancel()
			pulses[badge] = nil
		end
		scale.Scale = 1
		badge.Visible = false
	end
end

local function setEnabled(button: Instance, on: boolean)
	local enabled = button:FindFirstChild("EnabledGradient")
	local disabled = button:FindFirstChild("DisabledGradient")
	if enabled then
		enabled.Enabled = on
	end
	if disabled then
		disabled.Enabled = not on
	end
	if button:IsA("GuiButton") then
		button.Interactable = on
	end
end

function Quests.Find(gui: Instance)
	local frame = gui:WaitForChild("QuestsFrame")
	local header = frame:WaitForChild("Header")
	local reset = header:WaitForChild("ResetTimer")
	local tabs = frame:WaitForChild("TabBtns")
	local ui = {
		Gui = gui, Frame = frame, Close = header:WaitForChild("CloseBtn"), ResetTitle = reset:WaitForChild("Title"),
		ClaimAll = frame:FindFirstChild("ClaimAll"), Open = gui:FindFirstChild("Open"), Lists = {}, Tabs = {}, Timers = {},
	}
	for setId, name in LISTS do
		ui.Lists[setId] = frame:WaitForChild(name)
		ui.Lists[setId]:WaitForChild("Template").Visible = false
		ui.Tabs[setId] = tabs:WaitForChild(TABS[setId])
		ui.Timers[setId] = reset:WaitForChild(TIMERS[setId])
	end
	return ui
end

local function rows(data, setId: string)
	local set = data and data[setId]
	local out = {}
	for i, entry in (set and set.List or {}) do
		local quest = Cfg.Find(setId, entry.Id)
		if quest then
			table.insert(out, { Index = i, Text = string.format(quest.Text, quest.Goal), Goal = quest.Goal, Progress = math.min(entry.Progress, quest.Goal), Reward = quest.Reward, Claimed = entry.Claimed })
		end
	end
	local bonus = Cfg.Sets[setId].Bonus
	if bonus and set then
		local done = 0
		for _, entry in set.List do
			if entry.Claimed then
				done += 1
			end
		end
		table.insert(out, 1, { Bonus = true, Text = bonus.Text, Goal = #set.List, Progress = done, Reward = bonus.Reward, Claimed = set.Bonus == true })
	end
	return out
end

function Quests.Ready(data): (number, { [string]: number })
	local total, per = 0, {}
	for _, setId in Cfg.SetOrder do
		local n = 0
		for _, row in rows(data, setId) do
			if not row.Claimed and row.Progress >= row.Goal then
				n += 1
			end
		end
		per[setId] = n
		total += n
	end
	return total, per
end

local function allClaimed(data): boolean
	for _, setId in Cfg.SetOrder do
		for _, row in rows(data, setId) do
			if not row.Claimed and not row.Bonus then
				return false
			end
		end
	end
	return true
end

local function fit(list: GuiObject, count: number)
	if not list:IsA("ScrollingFrame") then
		return
	end
	local visible = Cfg.Window.VisibleRows
	local k = math.max(1, (TOP_PAD + count * (ROW_H + ROW_GAP)) / (TOP_PAD + visible * (ROW_H + ROW_GAP)))
	list.CanvasSize = UDim2.fromScale(0, k)
	list.UIListLayout.Padding = UDim.new(ROW_GAP / k, 0)
	list.UIPadding.PaddingTop = UDim.new(TOP_PAD / k, 0)
	for _, child in list:GetChildren() do
		if child:IsA("Frame") then
			child.Size = UDim2.new(child.Size.X.Scale, 0, ROW_H / k, 0)
		end
	end
end

local function pop(card: Frame, order: number, row)
	local scale = Instance.new("UIScale")
	scale.Scale = 0
	scale.Parent = card
	local fill = card.ProgressBar.Progress
	local number = card.ProgressBar.NumberLabel
	fill.Size = UDim2.fromScale(0, 1)
	number.Text = "0/" .. row.Goal
	task.delay((order - 1) * 0.08, function()
		if not card.Parent then
			return
		end
		TweenService:Create(scale, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		TweenService:Create(fill, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(math.clamp(row.Progress / row.Goal, 0, 1), 1) }):Play()
		local start = os.clock()
		while os.clock() - start < 0.4 and card.Parent do
			number.Text = math.floor((os.clock() - start) / 0.4 * row.Progress) .. "/" .. row.Goal
			task.wait(0.03)
		end
		if card.Parent then
			number.Text = row.Progress .. "/" .. row.Goal
		end
	end)
end

function Quests.Render(ui, setId: string, data, animate: boolean)
	local list = ui.Lists[setId]
	local template = list.Template
	for _, child in list:GetChildren() do
		if child:IsA("Frame") and child ~= template then
			child:Destroy()
		end
	end
	local buttons = {}
	local shown = rows(data, setId)
	for order, row in shown do
		local card = template:Clone()
		card.Name = if row.Bonus then "Bonus" else "Q" .. row.Index
		card.LayoutOrder = if row.Bonus then -1 else order
		card.UIGradient.Enabled = row.Bonus == true
		if row.Bonus then
			card.BackgroundTransparency = 0.8
		end
		card.QuestName.Text = row.Text
		local btn = card.ClaimBtn
		local ready = not row.Claimed and row.Progress >= row.Goal
		btn.Title.Text = if row.Claimed then "Claimed" else Cfg.RewardText(row.Reward)
		setEnabled(btn, ready)
		warning(btn, ready)
		card.ProgressBar.Progress.Size = UDim2.fromScale(math.clamp(row.Progress / row.Goal, 0, 1), 1)
		card.ProgressBar.NumberLabel.Text = row.Progress .. "/" .. row.Goal
		card.Visible = true
		card.Parent = list
		if animate then
			pop(card, order, row)
		end
		if ready then
			table.insert(buttons, { Button = btn, Bonus = row.Bonus, Index = row.Index })
		end
	end
	fit(list, #shown)
	return buttons
end

function Quests:Start()
	local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
	local PlayerData = require(script.Parent:WaitForChild("PlayerData"))
	local Hud = script.Parent:FindFirstChild("Hud") and require(script.Parent.Hud)
	local player = Players.LocalPlayer

	local gui = player:WaitForChild("PlayerGui"):WaitForChild("Quests", 15)
	if not gui then
		warn("[Quests] StarterGui.Quests is missing (run build_quests_frame.luau)")
		return
	end
	local ui = Quests.Find(gui)
	ui.Frame.Visible = false

	local state = { Set = Cfg.SetOrder[1] }
	local connections = {}
	local busy = false

	local function call(action: string, setId: string?, index: number?)
		if busy then
			return
		end
		busy = true
		local ok, res = pcall(function()
			return RemoteBank.Quests:InvokeServer(action, setId, index)
		end)
		busy = false
		if not ok then
			warn("[Quests] " .. tostring(res))
		elseif Hud and Hud.Notify and type(res) == "table" and res.Message ~= "" then
			Hud:Notify(res.Message, if res.Success then Color3.fromRGB(120, 255, 120) else Color3.fromRGB(255, 110, 110))
		end
	end

	local function refresh(animate: boolean?)
		local data = PlayerData:Get("Quests", {})
		local total, per = Quests.Ready(data)
		warning(ui.Open, total > 0)
		for setId, tab in ui.Tabs do
			warning(tab, (per[setId] or 0) > 0)
		end
		local product = Config.Products[Cfg.SkipProduct or ""]
		if ui.ClaimAll then
			ui.ClaimAll.Visible = product ~= nil and product.Id ~= 0 and not allClaimed(data)
		end
		for _, c in connections do
			c:Disconnect()
		end
		table.clear(connections)
		for setId, list in ui.Lists do
			list.Visible = setId == state.Set
			ui.Timers[setId].Visible = setId == state.Set
		end
		local name = Cfg.Sets[state.Set].Name
		ui.ResetTitle.Text = name:sub(1, 1) .. name:sub(2):lower() .. " Quests Reset In:"
		if not ui.Frame.Visible then
			return
		end
		for _, info in Quests.Render(ui, state.Set, data, animate == true) do
			table.insert(connections, info.Button.Activated:Connect(function()
				info.Button.Interactable = false
				if info.Bonus then
					call("Bonus", state.Set)
				else
					call("Claim", state.Set, info.Index)
				end
			end))
		end
	end

	local function toggle(show: boolean?)
		if show == nil then
			show = not ui.Frame.Visible
		end
		ui.Frame.Visible = show
		if show then
			if Hud and Hud.Open then
				Hud:Open("")
			end
			task.spawn(call, "Opened")
			refresh(true)
		end
	end

	for setId, tab in ui.Tabs do
		tab.Activated:Connect(function()
			if state.Set ~= setId then
				state.Set = setId
				refresh(true)
			end
		end)
	end
	ui.Close.Activated:Connect(function()
		toggle(false)
	end)
	if ui.Open then
		ui.Open.Activated:Connect(function()
			toggle()
		end)
	end
	if ui.ClaimAll then
		local product = Config.Products[Cfg.SkipProduct or ""]
		local buy = ui.ClaimAll:FindFirstChild("PurchaseBtn")
		if product and product.Id ~= 0 then
			task.spawn(function()
				local ok, info = pcall(function()
					return MarketplaceService:GetProductInfoAsync(product.Id, Enum.InfoType.Product)
				end)
				if ok and info and info.PriceInRobux then
					ui.ClaimAll.Price.Text = utf8.char(0xE002) .. " " .. info.PriceInRobux
				end
			end)
			if buy then
				buy.Activated:Connect(function()
					MarketplaceService:PromptProductPurchase(player, product.Id)
				end)
			end
		end
	end

	PlayerData:Wait()
	PlayerData:Watch({ "Quests" }, function()
		refresh(false)
	end)
	refresh(false)
	task.spawn(function()
		while true do
			task.wait(1)
			if ui.Frame.Visible then
				ui.Timers[state.Set].Text = clock(Cfg.SecondsLeft(state.Set), state.Set ~= "Daily")
			end
		end
	end)
end

return Quests
```
