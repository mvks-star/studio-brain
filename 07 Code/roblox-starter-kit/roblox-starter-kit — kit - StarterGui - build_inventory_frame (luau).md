---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterGui/build_inventory_frame.luau"
lines: 211
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterGui/build_inventory_frame.luau` (2026-12-06, 62ff3a5, 211 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local StarterGui = game:GetService("StarterGui")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local K = require(ReplicatedStorage.Modules.UIKit:Clone())
K.SetTheme("Studs")
local Cfg = require(ReplicatedStorage.Kit.InventoryConfig:Clone())

local CHECK = "rbxassetid://113622468789402"

local old = StarterGui:FindFirstChild("Inventory")
if old then
	local backups = game.ServerStorage:FindFirstChild("UIBackups") or Instance.new("Folder")
	backups.Name = "UIBackups"
	backups.Parent = game.ServerStorage
	old.Name = "Inventory_" .. os.time()
	old.Parent = backups
end

local gui = Instance.new("ScreenGui")
gui.Name = "Inventory"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local p = K.Panel({ Name = "Window", Title = "INVENTORY", Color = "Ocean", Aspect = 1.55, Size = UDim2.fromScale(0.6, 0.7), Parent = gui })
local win = p.Frame
local body = p.Body

local tabSpecs = {}
for _, c in Cfg.Categories do
	table.insert(tabSpecs, { Name = c.Id, Text = c.Name, Color = "Secondary" })
end
local tabs = K.TabBar({ Name = "Tabs", Tabs = tabSpecs, Size = UDim2.fromScale(0.6, 0.09), Position = UDim2.fromScale(0, 0), AnchorPoint = Vector2.zero, Parent = body })
tabs.Name = "Tabs"
for _, d in tabs:GetDescendants() do
	if d.Name == "Studs" then
		d:Destroy()
	end
end

local grid = K.ScrollGrid({ Name = "Grid", Columns = 4, CellAspect = 1, Gap = 0.025, Size = UDim2.fromScale(0.6, 0.885), Position = UDim2.fromScale(0, 1), AnchorPoint = Vector2.new(0, 1), Parent = body })
grid.BackgroundTransparency = 1
for _, d in grid:GetChildren() do
	if d:IsA("UIStroke") then
		d.Enabled = false
	end
end

local card = K.Card({ Name = "Template", Rarity = "Common", Title = "Item Name", Parent = grid })
card.Visible = false
local label = card.Tile.RarityLabel
local g = label:FindFirstChildOfClass("UIGradient")
if g then
	g:Destroy()
end
label.Name = "Value"
label.Text = "x1.5"
label.Size = UDim2.fromScale(0.92, 0.17)
label.Position = UDim2.fromScale(0.5, 0.86)
local cap = label:FindFirstChildOfClass("UITextSizeConstraint")
if cap then
	cap.MaxTextSize = 30
end
card.Tile.NameLabel.Position = UDim2.fromScale(0.5, 0.12)
card.Tile.NameLabel.Size = UDim2.fromScale(0.92, 0.15)
card.Tile.Icon.Position = UDim2.fromScale(0.5, 0.49)
card.Tile.Icon.Size = UDim2.fromScale(0.56, 0.56)
for _, name in { "EquippedPill", "LevelPill" } do
	local x = card:FindFirstChild(name)
	if x then
		x:Destroy()
	end
end
local badge = Instance.new("Frame")
badge.Name = "Check"
badge.Size = UDim2.fromScale(0.3, 0.3)
badge.SizeConstraint = Enum.SizeConstraint.RelativeXX
badge.AnchorPoint = Vector2.new(1, 0)
badge.Position = UDim2.fromScale(0.95, 0.05)
badge.ZIndex = 9
badge.Visible = false
badge.Parent = card.Tile
Instance.new("UICorner", badge).CornerRadius = UDim.new(0.5, 0)
K.Gradient(badge, "Primary")
local bs = Instance.new("UIStroke")
bs.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
bs.Color = Color3.fromRGB(16, 70, 10)
bs.Thickness = 2
bs.Parent = badge
local ci = Instance.new("ImageLabel")
ci.Name = "Icon"
ci.BackgroundTransparency = 1
ci.Image = CHECK
ci.Size = UDim2.fromScale(0.72, 0.72)
ci.AnchorPoint = Vector2.new(0.5, 0.5)
ci.Position = UDim2.fromScale(0.5, 0.5)
ci.ZIndex = 10
ci.Parent = badge
local hit = Instance.new("TextButton")
hit.Name = "Hit"
hit.Text = ""
hit.BackgroundTransparency = 1
hit.Size = UDim2.fromScale(1, 1)
hit.ZIndex = 20
hit.Parent = card

local det = K.Inset({ Name = "Details", Style = "Dark", Size = UDim2.fromScale(0.375, 1), Position = UDim2.fromScale(1, 0), AnchorPoint = Vector2.new(1, 0), Parent = body })
K.Text({ Name = "Rarity", Text = "LEGENDARY", Weight = "ExtraBold", Size = UDim2.fromScale(0.9, 0.05), Position = UDim2.fromScale(0.5, 0.045), Max = 22, Parent = det })
local preview = K.Card({ Name = "Preview", Rarity = "Legendary", Title = "", Stroke = 0.015, Size = UDim2.fromScale(0.52, 0.52), Parent = det })
preview.SizeConstraint = Enum.SizeConstraint.RelativeXX
preview.AnchorPoint = Vector2.new(0.5, 0)
preview.Position = UDim2.fromScale(0.5, 0.08)
preview.Tile.RarityLabel.Visible = false
preview.Tile.NameLabel.Visible = false
for _, name in { "EquippedPill", "LevelPill" } do
	local x = preview:FindFirstChild(name)
	if x then
		x:Destroy()
	end
end
K.Text({ Name = "ItemName", Text = "Item Name", Size = UDim2.fromScale(0.9, 0.07), Position = UDim2.fromScale(0.5, 0.49), Max = 34, Parent = det })

local statsHolder = Instance.new("Frame")
statsHolder.Name = "Stats"
statsHolder.BackgroundTransparency = 1
statsHolder.AnchorPoint = Vector2.new(0.5, 0)
statsHolder.Position = UDim2.fromScale(0.5, 0.545)
statsHolder.Size = UDim2.fromScale(0.88, 0.24)
statsHolder.Parent = det
local list = Instance.new("UIListLayout")
list.SortOrder = Enum.SortOrder.LayoutOrder
list.Padding = UDim.new(0.06, 0)
list.Parent = statsHolder
for i, stat in Cfg.Stats do
	local row = Instance.new("Frame")
	row.Name = stat.Id
	row.LayoutOrder = i
	row.BackgroundTransparency = 1
	row.Size = UDim2.fromScale(1, 0.29)
	row.Parent = statsHolder
	K.Text({ Name = "Label", Text = stat.Name, Weight = "Bold", AlignX = "Left", Size = UDim2.fromScale(0.62, 0.48), Position = UDim2.fromScale(0, 0), AnchorPoint = Vector2.zero, Max = 20, Parent = row })
	K.Text({ Name = "Value", Text = "x1.5", AlignX = "Right", Size = UDim2.fromScale(0.36, 0.48), Position = UDim2.fromScale(1, 0), AnchorPoint = Vector2.new(1, 0), Max = 20, Color = Color3.fromRGB(120, 255, 110), Parent = row })
	local track = Instance.new("Frame")
	track.Name = "Track"
	track.BackgroundColor3 = Color3.fromRGB(20, 24, 32)
	track.BackgroundTransparency = 0.2
	track.Position = UDim2.fromScale(0, 0.6)
	track.Size = UDim2.fromScale(1, 0.38)
	track.ClipsDescendants = true
	track.Parent = row
	Instance.new("UICorner", track).CornerRadius = UDim.new(0.5, 0)
	local ts = Instance.new("UIStroke")
	ts.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	ts.Color = Color3.fromRGB(0, 0, 0)
	ts.Thickness = 1.5
	ts.Parent = track
	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.Size = UDim2.fromScale(0.6, 1)
	fill.Parent = track
	Instance.new("UICorner", fill).CornerRadius = UDim.new(0.5, 0)
	K.Gradient(fill, "Primary")
end

K.Button({ Name = "Equip", Text = "EQUIP", Color = "Primary", Studs = false, Size = UDim2.fromScale(0.88, 0.11), Position = UDim2.fromScale(0.5, 0.965), AnchorPoint = Vector2.new(0.5, 1), Max = 32, Parent = det })
local empty = K.Text({ Name = "Empty", Text = "Nothing here yet", Weight = "Bold", Size = UDim2.fromScale(0.5, 0.08), Position = UDim2.fromScale(0.3, 0.5), Max = 26, Parent = body })
empty.Visible = false

local open = K.HUDTile({ Name = "Open", Text = "Items", Glyph = "I", Color = "Ocean", Size = UDim2.fromScale(0.1, 0.1), Parent = gui })
open.SizeConstraint = Enum.SizeConstraint.RelativeYY
open.AnchorPoint = Vector2.new(0, 0.5)
open.Position = UDim2.fromScale(0.015, 0.5)

card.Visible = true
K.FinalizeStuds(gui)
card.Visible = false

for _, d in gui:GetDescendants() do
	if d:IsA("Frame") and (d.Name == "BG" or d.Name == "Tile") then
		d.ClipsDescendants = true
	end
end

win.Visible = false
gui.Parent = StarterGui

local function overflow(root)
	local bad = {}
	local a0, a1 = root.AbsolutePosition, root.AbsolutePosition + root.AbsoluteSize
	for _, d in root:GetDescendants() do
		if d:IsA("GuiObject") and d.Visible and d.Name ~= "Hit" then
			local clipped = false
			local q = d.Parent
			while q and q ~= root do
				if q:IsA("GuiObject") and q.ClipsDescendants then
					clipped = true
					break
				end
				q = q.Parent
			end
			local b0, b1 = d.AbsolutePosition, d.AbsolutePosition + d.AbsoluteSize
			if not clipped and (b0.X < a0.X - 1 or b0.Y < a0.Y - 1 or b1.X > a1.X + 1 or b1.Y > a1.Y + 1) then
				table.insert(bad, d:GetFullName())
			end
		end
	end
	return bad
end

return { Header = overflow(p.Header), Equip = overflow(det.Equip), Open = overflow(open) }
```
