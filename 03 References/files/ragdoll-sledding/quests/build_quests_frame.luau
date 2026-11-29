local StarterGui = game:GetService("StarterGui")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local K = require(ReplicatedStorage.Modules.UIKit:Clone())
K.SetTheme("Studs")

local COIN = "rbxassetid://78815215542894"
local TARGET = "rbxassetid://116659440541435"
local CHECK = "rbxassetid://113622468789402"
local GOLD = Color3.fromRGB(255, 214, 64)

local old = StarterGui:FindFirstChild("Quests")
if old then
	local backups = game.ServerStorage:FindFirstChild("UIBackups") or Instance.new("Folder")
	backups.Name = "UIBackups"
	backups.Parent = game.ServerStorage
	old.Name = "Quests_" .. os.time()
	old.Parent = backups
end

local gui = Instance.new("ScreenGui")
gui.Name = "Quests"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local p = K.Panel({ Name = "Window", Title = "QUESTS", Color = "Ocean", Aspect = 1.61, HeaderHeight = 0.139, Size = UDim2.fromScale(0.5375, 0.593), Parent = gui })
p.Title.Size = UDim2.new(0.45, 0, p.Title.Size.Y.Scale, 0)
local body = p.Body

local tabs = K.TabBar({ Name = "Tabs", Tabs = { { Name = "Daily", Text = "DAILY", Color = "Cyan" }, { Name = "Weekly", Text = "WEEKLY", Color = "Cyan" } }, Size = UDim2.fromScale(0.373, 0.1), Position = UDim2.fromScale(0, 0), AnchorPoint = Vector2.zero, Parent = body })
tabs.Name = "Tabs"
for _, d in tabs:GetDescendants() do
	if d.Name == "Studs" then
		d:Destroy()
	end
end
for _, b in tabs:GetChildren() do
	if b:IsA("GuiButton") then
		local badge = Instance.new("Frame")
		badge.Name = "Badge"
		badge.Size = UDim2.fromScale(0.26, 0.26)
		badge.SizeConstraint = Enum.SizeConstraint.RelativeXX
		badge.AnchorPoint = Vector2.new(0.5, 0.5)
		badge.Position = UDim2.fromScale(0.97, 0.08)
		badge.BackgroundColor3 = Color3.fromRGB(230, 30, 30)
		badge.ZIndex = 12
		badge.Visible = false
		badge.Parent = b
		Instance.new("UICorner", badge).CornerRadius = UDim.new(0.5, 0)
		local st = Instance.new("UIStroke")
		st.Color = Color3.new(0, 0, 0)
		st.Thickness = 1.5
		st.Parent = badge
		K.Text({ Name = "Count", Text = "1", Size = UDim2.fromScale(0.9, 0.9), Position = UDim2.fromScale(0.5, 0.5), Max = 18, ZIndex = 13, Parent = badge })
	end
end

local timer = K.Text({ Name = "Reset", Text = "Resets in 12:00:00", Weight = "ExtraBold", AlignX = "Right", Size = UDim2.fromScale(0.361, 0.07), Position = UDim2.fromScale(1, 0.05), AnchorPoint = Vector2.new(1, 0.5), Max = 22, Color = Color3.fromRGB(175, 225, 255), Parent = body })

local list = Instance.new("ScrollingFrame")
list.Name = "List"
list.BackgroundTransparency = 1
list.BorderSizePixel = 0
list.Position = UDim2.fromScale(0, 0.1296)
list.Size = UDim2.fromScale(1, 0.7222)
list.CanvasSize = UDim2.new()
list.AutomaticCanvasSize = Enum.AutomaticSize.Y
list.ScrollBarThickness = 5
list.ScrollBarImageColor3 = Color3.new(1, 1, 1)
list.ScrollBarImageTransparency = 0.4
list.ScrollingDirection = Enum.ScrollingDirection.Y
list.Parent = body
local pad = Instance.new("UIPadding")
pad.PaddingTop = UDim.new(0.03, 0)
pad.PaddingLeft = UDim.new(0.0114, 0)
pad.PaddingRight = UDim.new(0.0114, 0)
pad.Parent = list
local layout = Instance.new("UIListLayout")
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = list

local slot = Instance.new("Frame")
slot.Name = "Template"
slot.BackgroundTransparency = 1
slot.Size = UDim2.fromScale(1, 0.0837)
slot.SizeConstraint = Enum.SizeConstraint.RelativeXX
slot.Parent = list
local row = K.Inset({ Name = "Row", Style = "Light", Size = UDim2.fromScale(1, 0.886), Position = UDim2.fromScale(0.5, 0), AnchorPoint = Vector2.new(0.5, 0), Parent = slot })
row.Position = UDim2.fromScale(0.5, 0)
row.AnchorPoint = Vector2.new(0.5, 0)
row.Size = UDim2.fromScale(1, 0.886)
local well = K.Inset({ Name = "IconWell", Style = "Dark", Size = UDim2.fromScale(0.769, 0.769), Parent = row })
well.SizeConstraint = Enum.SizeConstraint.RelativeYY
well.AnchorPoint = Vector2.new(0, 0.5)
well.Position = UDim2.fromScale(0.0097, 0.5)
local icon = Instance.new("ImageLabel")
icon.Name = "Icon"
icon.BackgroundTransparency = 1
icon.Image = TARGET
icon.AnchorPoint = Vector2.new(0.5, 0.5)
icon.Position = UDim2.fromScale(0.5, 0.5)
icon.Size = UDim2.fromScale(0.78, 0.78)
icon.ZIndex = 4
icon.Parent = well
K.Text({ Name = "QuestTitle", Text = "Finish 5 sled runs", AlignX = "Left", Size = UDim2.fromScale(0.545, 0.41), Position = UDim2.fromScale(0.0837, 0.103), AnchorPoint = Vector2.zero, Max = 30, Parent = row })
local bar = K.Inset({ Name = "Bar", Style = "Dark", Size = UDim2.fromScale(0.545, 0.308), Parent = row })
bar.AnchorPoint = Vector2.zero
bar.Position = UDim2.fromScale(0.0837, 0.564)
bar.Size = UDim2.fromScale(0.545, 0.308)
bar.ClipsDescendants = true
local fill = Instance.new("Frame")
fill.Name = "Fill"
fill.Size = UDim2.fromScale(0.6, 1)
fill.Parent = bar
K.Gradient(fill, "Primary")
K.Text({ Name = "Amount", Text = "3 / 5", Size = UDim2.fromScale(1, 0.95), Position = UDim2.fromScale(0.5, 0.5), Max = 22, ZIndex = 3, Parent = bar })
local pill = K.Inset({ Name = "Reward", Style = "Dark", Size = UDim2.fromScale(0.146, 0.564), Parent = row })
pill.AnchorPoint = Vector2.zero
pill.Position = UDim2.fromScale(0.652, 0.218)
pill.Size = UDim2.fromScale(0.146, 0.564)
local coin = Instance.new("ImageLabel")
coin.Name = "Icon"
coin.BackgroundTransparency = 1
coin.Image = COIN
coin.SizeConstraint = Enum.SizeConstraint.RelativeYY
coin.Size = UDim2.fromScale(0.8, 0.8)
coin.AnchorPoint = Vector2.new(0, 0.5)
coin.Position = UDim2.fromScale(0.06, 0.5)
coin.Parent = pill
K.Text({ Name = "Amount", Text = "500", AlignX = "Right", Size = UDim2.fromScale(0.58, 0.7), Position = UDim2.fromScale(0.94, 0.5), AnchorPoint = Vector2.new(1, 0.5), Max = 24, Color = GOLD, Parent = pill })
local action = K.Button({ Name = "Action", Text = "CLAIM", Color = "Primary", Studs = false, Size = UDim2.fromScale(0.165, 0.667), Position = UDim2.fromScale(0.988, 0.5), AnchorPoint = Vector2.new(1, 0.5), Max = 28, Parent = row })
action.AnchorPoint = Vector2.new(1, 0.5)
action.Position = UDim2.fromScale(0.988, 0.5)
action.Size = UDim2.fromScale(0.165, 0.667)

local footer = Instance.new("Frame")
footer.Name = "Footer"
footer.BackgroundTransparency = 1
footer.AnchorPoint = Vector2.new(0, 1)
footer.Position = UDim2.fromScale(0, 1)
footer.Size = UDim2.fromScale(1, 0.1185)
footer.Parent = body
local bonus = K.Inset({ Name = "Bonus", Style = "Dark", Size = UDim2.fromScale(0.7376, 1), Parent = footer })
bonus.AnchorPoint = Vector2.zero
bonus.Position = UDim2.fromScale(0, 0)
bonus.Size = UDim2.fromScale(0.7376, 1)
local bTile = Instance.new("Frame")
bTile.Name = "IconTile"
bTile.SizeConstraint = Enum.SizeConstraint.RelativeYY
bTile.Size = UDim2.fromScale(0.78, 0.78)
bTile.AnchorPoint = Vector2.new(0, 0.5)
bTile.Position = UDim2.fromScale(0.012, 0.5)
bTile.Parent = bonus
Instance.new("UICorner", bTile).CornerRadius = UDim.new(0.18, 0)
K.Gradient(bTile, "Amber")
local bIcon = Instance.new("ImageLabel")
bIcon.Name = "Icon"
bIcon.BackgroundTransparency = 1
bIcon.Image = COIN
bIcon.AnchorPoint = Vector2.new(0.5, 0.5)
bIcon.Position = UDim2.fromScale(0.5, 0.5)
bIcon.Size = UDim2.fromScale(0.8, 0.8)
bIcon.Parent = bTile
K.Text({ Name = "Title", Text = "Complete all daily quests", AlignX = "Left", Size = UDim2.fromScale(0.6, 0.42), Position = UDim2.fromScale(0.115, 0.08), AnchorPoint = Vector2.zero, Max = 22, Parent = bonus })
local bBar = Instance.new("Frame")
bBar.Name = "Bar"
bBar.BackgroundColor3 = Color3.fromRGB(20, 24, 32)
bBar.AnchorPoint = Vector2.zero
bBar.Position = UDim2.fromScale(0.115, 0.58)
bBar.Size = UDim2.fromScale(0.67, 0.28)
bBar.ClipsDescendants = true
bBar.Parent = bonus
Instance.new("UICorner", bBar).CornerRadius = UDim.new(0.5, 0)
local bFill = Instance.new("Frame")
bFill.Name = "Fill"
bFill.Size = UDim2.fromScale(0.33, 1)
bFill.Parent = bBar
Instance.new("UICorner", bFill).CornerRadius = UDim.new(0.5, 0)
K.Gradient(bFill, "Amber")
K.Text({ Name = "Amount", Text = "+1000", AlignX = "Right", Size = UDim2.fromScale(0.18, 0.6), Position = UDim2.fromScale(0.985, 0.5), AnchorPoint = Vector2.new(1, 0.5), Max = 26, Color = GOLD, Parent = bonus })
K.Button({ Name = "ClaimAll", Text = "CLAIM ALL (0)", Color = "Primary", Studs = false, Size = UDim2.fromScale(0.2471, 1), Position = UDim2.fromScale(1, 0.5), AnchorPoint = Vector2.new(1, 0.5), Max = 30, Parent = footer })

local open = K.HUDTile({ Name = "Open", Text = "Quests", Glyph = "Q", Color = "Ocean", Size = UDim2.fromScale(0.1, 0.1), Parent = gui })
open.SizeConstraint = Enum.SizeConstraint.RelativeYY
open.AnchorPoint = Vector2.new(0, 0.5)
open.Position = UDim2.fromScale(0.015, 0.63)
local badge = Instance.new("Frame")
badge.Name = "Badge"
badge.Size = UDim2.fromScale(0.36, 0.36)
badge.SizeConstraint = Enum.SizeConstraint.RelativeXX
badge.AnchorPoint = Vector2.new(0.5, 0.5)
badge.Position = UDim2.fromScale(0.92, 0.08)
badge.BackgroundColor3 = Color3.fromRGB(230, 30, 30)
badge.ZIndex = 12
badge.Visible = false
badge.Parent = open
Instance.new("UICorner", badge).CornerRadius = UDim.new(0.5, 0)
local bst = Instance.new("UIStroke")
bst.Color = Color3.new(0, 0, 0)
bst.Thickness = 2
bst.Parent = badge
K.Text({ Name = "Count", Text = "1", Size = UDim2.fromScale(0.9, 0.9), Position = UDim2.fromScale(0.5, 0.5), Max = 24, ZIndex = 13, Parent = badge })

K.FinalizeStuds(gui)
for _, d in gui:GetDescendants() do
	if d:IsA("Frame") and d.Name == "BG" then
		d.ClipsDescendants = true
	end
end
slot.Visible = false
p.Frame.Visible = false
gui.Parent = StarterGui
return "built"
