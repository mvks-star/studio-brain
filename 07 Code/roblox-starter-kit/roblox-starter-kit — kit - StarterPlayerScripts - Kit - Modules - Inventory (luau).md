---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Inventory.luau"
lines: 243
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterPlayerScripts/Kit/Modules/Inventory.luau` (2026-12-06, 62ff3a5, 243 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Kit = ReplicatedStorage:WaitForChild("Kit")
local Cfg = require(Kit:WaitForChild("InventoryConfig"))

local Inventory = {}

local RARITY_RANK = {}
for i, r in Cfg.RarityOrder do
	RARITY_RANK[r] = i
end

local GREEN = Color3.fromRGB(110, 255, 90)

local function mult(v: number): string
	return "x" .. (string.format("%.2f", v):gsub("0+$", ""):gsub("%.$", ""))
end

local function bestStat(item): number
	local best = 1
	for _, stat in Cfg.Stats do
		best = math.max(best, item.Stats[stat.Id] or 1)
	end
	return best
end

function Inventory.Find(gui: Instance)
	local win = gui:WaitForChild("Window")
	local body = win:WaitForChild("Body")
	local det = body:WaitForChild("Details")
	return {
		Gui = gui, Frame = win, Close = win:FindFirstChild("Close", true), Tabs = body:WaitForChild("Tabs"), Grid = body:WaitForChild("Grid"),
		Template = body.Grid:WaitForChild("Template"), Details = det, Rarity = det:WaitForChild("Rarity"), Preview = det:WaitForChild("Preview"),
		Name = det:WaitForChild("ItemName"), Stats = det:WaitForChild("Stats"), Equip = det:WaitForChild("Equip"), Empty = body:FindFirstChild("Empty"),
		Open = gui:FindFirstChild("Open"),
	}
end

function Inventory.Sorted(items, equipped, category: string)
	local list = {}
	for uid, entry in items do
		local item = Cfg.Items[entry.Id]
		if item and item.Category == category then
			table.insert(list, { Uid = uid, Id = entry.Id, Item = item, Equipped = equipped[uid] == true })
		end
	end
	table.sort(list, function(a, b)
		if a.Equipped ~= b.Equipped then
			return a.Equipped
		end
		local ra, rb = RARITY_RANK[a.Item.Rarity] or 0, RARITY_RANK[b.Item.Rarity] or 0
		if ra ~= rb then
			return ra > rb
		end
		local sa, sb = Cfg.Score(a.Id), Cfg.Score(b.Id)
		if sa ~= sb then
			return sa > sb
		end
		return a.Uid < b.Uid
	end)
	return list
end

local function maxStat(category: string, statId: string): number
	local m = 1
	for _, item in Cfg.Items do
		if item.Category == category then
			m = math.max(m, item.Stats[statId] or 1)
		end
	end
	return m
end

function Inventory.Render(K, ui, state)
	local items = state.Items or {}
	local equipped = state.Equipped or {}
	local category = Cfg.Category(state.Category) or Cfg.Categories[1]
	local list = Inventory.Sorted(items, equipped, category.Id)

	for _, b in ui.Tabs:GetChildren() do
		if b:IsA("GuiButton") then
			K.SetTabSelected(b, b.Name == category.Id)
		end
	end
	for _, child in ui.Grid:GetChildren() do
		if child:IsA("Frame") and child ~= ui.Template then
			child:Destroy()
		end
	end
	if state.Selected and (not items[state.Selected] or not Cfg.Items[items[state.Selected].Id] or Cfg.Items[items[state.Selected].Id].Category ~= category.Id) then
		state.Selected = nil
	end
	state.Selected = state.Selected or (list[1] and list[1].Uid)

	local hits = {}
	for i, row in list do
		local card = ui.Template:Clone()
		card.Name = row.Uid
		card.LayoutOrder = i
		K.ApplyRarity(card, row.Item.Rarity)
		card.Tile.NameLabel.Text = row.Item.Name
		card.Tile.Icon.Image = row.Item.Icon
		card.Tile.Value.Text = if row.Equipped then "EQUIPPED" else mult(bestStat(row.Item))
		card.Tile.Value.TextColor3 = if row.Equipped then GREEN else Color3.new(1, 1, 1)
		card.Select.Visible = row.Uid == state.Selected
		card.Visible = true
		card.Parent = ui.Grid
		hits[row.Uid] = card.Hit
	end
	if ui.Empty then
		ui.Empty.Visible = #list == 0
	end

	local sel = state.Selected and items[state.Selected]
	local item = sel and Cfg.Items[sel.Id]
	ui.Details.Visible = item ~= nil
	if item then
		ui.Rarity.Text = string.upper(item.Rarity)
		local grad = ui.Rarity:FindFirstChildOfClass("UIGradient")
		if grad then
			grad:Destroy()
		end
		pcall(K.Gradient, ui.Rarity, item.Rarity)
		K.ApplyRarity(ui.Preview, item.Rarity)
		ui.Preview.Tile.Icon.Image = item.Icon
		ui.Preview.Tile.RarityLabel.Visible = false
		ui.Preview.Tile.NameLabel.Visible = false
		ui.Name.Text = item.Name
		for _, stat in Cfg.Stats do
			local row = ui.Stats:FindFirstChild(stat.Id)
			if row then
				local v = item.Stats[stat.Id] or 1
				local top = maxStat(category.Id, stat.Id)
				row.Value.Text = mult(v)
				row.Value.TextColor3 = if v > 1 then GREEN else Color3.fromRGB(200, 200, 200)
				row.Track.Fill.Size = UDim2.fromScale(if top > 1 then math.clamp((v - 1) / (top - 1), 0.04, 1) else 0.04, 1)
			end
		end
		local isEquipped = equipped[state.Selected] == true
		ui.Equip.Title.Text = if isEquipped then "EQUIPPED" else "EQUIP"
		K.SetColor(ui.Equip, if isEquipped then "Disabled" else "Primary")
	end
	return hits
end

function Inventory:Start()
	local RemoteBank = require(Kit:WaitForChild("RemoteBank"))
	local PlayerData = require(script.Parent:WaitForChild("PlayerData"))
	local Hud = script.Parent:FindFirstChild("Hud") and require(script.Parent.Hud)
	local K = require(ReplicatedStorage:WaitForChild("Modules"):WaitForChild("UIKit"))
	K.SetTheme("Studs")

	local gui = Players.LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("Inventory", 15)
	if not gui then
		warn("[Inventory] StarterGui.Inventory is missing")
		return
	end
	local ui = Inventory.Find(gui)
	ui.Frame.Visible = false

	local state = { Category = Cfg.Categories[1].Id, Selected = nil, Items = {}, Equipped = {} }
	local busy = false

	local refresh
	refresh = function()
		local inv = PlayerData:Get("Inventory", {})
		state.Items = inv.Items or {}
		state.Equipped = inv.Equipped or {}
		if not ui.Frame.Visible then
			return
		end
		for uid, hit in Inventory.Render(K, ui, state) do
			hit.Activated:Connect(function()
				state.Selected = uid
				refresh()
			end)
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
			refresh()
		end
	end

	for _, b in ui.Tabs:GetChildren() do
		if b:IsA("GuiButton") then
			b.Activated:Connect(function()
				state.Category = b.Name
				state.Selected = nil
				refresh()
			end)
		end
	end
	ui.Equip.Activated:Connect(function()
		if busy or not state.Selected or state.Equipped[state.Selected] then
			return
		end
		busy = true
		local ok, res = pcall(function()
			return RemoteBank.Inventory:InvokeServer("Equip", state.Selected)
		end)
		busy = false
		if not ok then
			warn("[Inventory] " .. tostring(res))
		elseif Hud and Hud.Notify and type(res) == "table" then
			Hud:Notify(res.Message or "", if res.Success then Color3.fromRGB(120, 255, 120) else Color3.fromRGB(255, 110, 110))
		end
	end)
	if ui.Close then
		ui.Close.Activated:Connect(function()
			toggle(false)
		end)
	end
	if ui.Open then
		ui.Open.Activated:Connect(function()
			toggle()
		end)
	end
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode.G then
			toggle()
		end
	end)

	PlayerData:Wait()
	PlayerData:Watch({ "Inventory" }, function()
		refresh()
	end)
	refresh()
end

return Inventory
```
