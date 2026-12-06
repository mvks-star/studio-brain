-- AkieDev "Ultimate Cartoon UI Pack" batch 2: LAYOUTS only, look = Studs theme (owner 6.12).
-- Run in Studio edit mode with execute_luau. Needs ReplicatedStorage.Modules.UIKit. Builds StarterGui.AkieDevBatch2:
-- Codes, Settings, AdminPanel, ServerMessage, Stats (Visible = false) + RarityBar (HUD strip, Visible = false).
-- Generic placeholder content; player-name labels use "OnlyTwentyCharacters" (20-char rule).
local K = require(game.ReplicatedStorage.Modules.UIKit:Clone())
K.SetTheme("Studs")
local SG = game.StarterGui
local old = SG:FindFirstChild("AkieDevBatch2") if old then old:Destroy() end
local gui = Instance.new("ScreenGui") gui.Name = "AkieDevBatch2" gui.IgnoreGuiInset = true gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling gui.ResetOnSpawn = false gui.Enabled = false gui.Parent = SG

local ICON = { Coin = "rbxassetid://78815215542894", Clock = "rbxassetid://71375269602278", Dice = "rbxassetid://120761386242490",
	Rocket = "rbxassetid://136820448140013", Upgrade = "rbxassetid://89894406098582", Hammer = "rbxassetid://126327050526733", PH = "rbxassetid://121789793513013" }
local function noStuds(o) for _, d in o:GetDescendants() do if d.Name == "Studs" then d:Destroy() end end return o end
local function txt(parent, name, text, x, y, w, h, opt)
	opt = opt or {}
	return K.Text{ Name = name, Text = text, Weight = opt.Weight or "Heavy", Max = opt.Max or 28, Stroke = opt.Stroke or 0.12,
		Gradient = opt.Gradient, Color = opt.Color, AlignX = opt.AlignX, Size = UDim2.fromScale(w, h), Position = UDim2.fromScale(x, y),
		AnchorPoint = opt.Anchor or Vector2.new(0.5, 0.5), ZIndex = opt.Z or 4, Parent = parent }
end
local function btn(parent, name, text, color, x, y, w, h, opt)
	opt = opt or {}
	local b = K.Button{ Name = name, Text = text, Color = color, Bevel = 0.07, TextScale = opt.TextScale or 0.56,
		Size = UDim2.fromScale(w, h), Position = UDim2.fromScale(x, y), LayoutOrder = opt.Order, ZIndex = opt.Z or 4, Parent = parent }
	if not opt.Studs then noStuds(b) end
	return b
end
local function vlist(parent, pad)
	local l = Instance.new("UIListLayout") l.SortOrder = Enum.SortOrder.LayoutOrder l.Padding = UDim.new(pad, 0)
	l.HorizontalAlignment = Enum.HorizontalAlignment.Center l.VerticalAlignment = Enum.VerticalAlignment.Center l.Parent = parent
end
local function hlist(parent, pad)
	local l = Instance.new("UIListLayout") l.FillDirection = Enum.FillDirection.Horizontal l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(pad, 0) l.HorizontalAlignment = Enum.HorizontalAlignment.Center l.VerticalAlignment = Enum.VerticalAlignment.Center l.Parent = parent
end
local function holder(parent, name, x, y, w, h)
	local f = Instance.new("Frame") f.Name = name f.BackgroundTransparency = 1 f.Size = UDim2.fromScale(w, h)
	f.Position = UDim2.fromScale(x, y) f.AnchorPoint = Vector2.new(0.5, 0.5) f.ZIndex = 3 f.Parent = parent
	return f
end
local function input(parent, name, placeholder, x, y, w, h, max)
	local box = K.Inset{ Name = name, Style = "Dark", Size = UDim2.fromScale(w, h), Position = UDim2.fromScale(x, y), Parent = parent }
	local tb = Instance.new("TextBox") tb.Name = "Input" tb.BackgroundTransparency = 1 tb.Size = UDim2.fromScale(0.92, 0.6)
	tb.Position = UDim2.fromScale(0.5, 0.5) tb.AnchorPoint = Vector2.new(0.5, 0.5) tb.Text = "" tb.PlaceholderText = placeholder
	tb.PlaceholderColor3 = Color3.fromHex("#8A96A8") tb.TextColor3 = Color3.new(1, 1, 1) tb.FontFace = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold)
	tb.TextScaled = true tb.ClearTextOnFocus = false tb.ZIndex = 5 tb.Parent = box
	local c = Instance.new("UITextSizeConstraint") c.MaxTextSize = max or 22 c.Parent = tb
	return box
end
local windows = {}
local function panel(name, title, color, icon, aspect, h, headerH)
	local W = K.Panel{ Name = name, Title = title, Color = color, Icon = icon, Aspect = aspect, HeaderHeight = headerH or 0.15,
		Margin = 0.03, Size = UDim2.fromScale(0.9, h), Position = UDim2.fromScale(0.5, 0.5), Visible = false, Parent = gui }
	table.insert(windows, W.Frame)
	return W
end

-- 1. Codes: one line, code box, Redeem.
do
	local W = panel("Codes", "Codes", "Ocean", ICON.PH, 1.64, 0.4, 0.18)
	local B = W.Body
	txt(B, "Info", "Follow us on X to get weekly codes", 0.5, 0.12, 0.9, 0.16, { Weight = "ExtraBold", Max = 22 })
	input(B, "CodeBox", "Enter code here...", 0.5, 0.45, 0.6, 0.28, 24)
	btn(B, "RedeemBtn", "Redeem", "Primary", 0.5, 0.82, 0.32, 0.24)
end

-- 2. Settings: rows = name left + On/Off toggle right.
do
	local W = panel("Settings", "Settings", "Ocean", ICON.PH, 0.99, 0.6, 0.13)
	local B = W.Body
	local list = holder(B, "List", 0.5, 0.5, 1, 1) vlist(list, 0.03)
	for i, s in { { "Music", false }, { "VFX", true }, { "Shadows", true }, { "SFX", false }, { "Textures", true } } do
		local row = K.Inset{ Name = s[1], Style = "Dark", Size = UDim2.fromScale(1, 0.17), Parent = list } row.LayoutOrder = i
		txt(row, "Label", s[1], 0.05, 0.5, 0.55, 0.5, { AlignX = "Left", Anchor = Vector2.new(0, 0.5), Max = 26 })
		local t = btn(row, "Toggle", s[2] and "On" or "Off", s[2] and "Primary" or "Danger", 0.8, 0.5, 0.26, 0.56, { TextScale = 0.6 })
		t:SetAttribute("On", s[2])
	end
end

-- 3. Admin panel: players | commands | selected user + Execute / announcements (Global, Server, text box).
do
	local W = panel("AdminPanel", "Admin Panel", "Violet", ICON.PH, 1.5, 0.56, 0.13)
	local B = W.Body
	local players = K.Inset{ Name = "Players", Style = "Dark", Size = UDim2.fromScale(0.34, 1), Position = UDim2.fromScale(0.17, 0.5), Parent = B } -- wide: 20-char names
	local pl = holder(players, "List", 0.5, 0.5, 0.86, 0.94) vlist(pl, 0.03)
	for i = 1, 5 do
		local b = K.Button{ Name = "Player" .. i, Text = "OnlyTwentyCharacters", Color = "Info", Icon = ICON.PH, Bevel = 0.07, TextScale = 0.42,
			Size = UDim2.fromScale(1, 0.14), LayoutOrder = i, ZIndex = 4, Parent = pl }
		noStuds(b) b.Title.Size = UDim2.new(b.Title.Size.X.Scale, 0, 0.6, 0) -- Icon variant title is small by default
	end
	local cmds = K.Inset{ Name = "Commands", Style = "Dark", Size = UDim2.fromScale(0.2, 1), Position = UDim2.fromScale(0.465, 0.5), Parent = B }
	local cl = holder(cmds, "List", 0.5, 0.5, 0.86, 0.94) vlist(cl, 0.03)
	for i, c in { ":Kick", ":Ban", ":Mute", ":Teleport", ":Give" } do btn(cl, "Cmd" .. i, c, "Amber", 0, 0, 1, 0.14, { Order = i, TextScale = 0.5 }) end
	local user = K.Inset{ Name = "Target", Style = "Dark", Size = UDim2.fromScale(0.42, 0.4), Position = UDim2.fromScale(0.79, 0.2), Parent = B }
	txt(user, "User", "USER: Not selected", 0.5, 0.2, 0.92, 0.2, { Max = 22 })
	txt(user, "Command", "Command: Kick", 0.5, 0.42, 0.9, 0.16, { Weight = "ExtraBold", Max = 18, Color = Color3.fromHex("#B8C4D6") })
	btn(user, "ExecuteBtn", "Execute", "Primary", 0.5, 0.75, 0.7, 0.3)
	local ann = K.Inset{ Name = "Announcements", Style = "Dark", Size = UDim2.fromScale(0.42, 0.57), Position = UDim2.fromScale(0.79, 0.715), Parent = B }
	txt(ann, "Title", "Announcements", 0.5, 0.12, 0.9, 0.15, { Max = 22 })
	txt(ann, "Info", "Send a message to every server or only this one", 0.5, 0.32, 0.9, 0.2, { Weight = "Bold", Max = 14 })
	btn(ann, "GlobalBtn", "Global", "Pink", 0.29, 0.58, 0.4, 0.18, { TextScale = 0.5 })
	btn(ann, "ServerBtn", "Server", "Primary", 0.71, 0.58, 0.4, 0.18, { TextScale = 0.5 })
	input(ann, "MessageBox", "Type here...", 0.5, 0.84, 0.9, 0.2, 18)
end

-- 4. Server message: headline, text well, OK.
do
	local W = panel("ServerMessage", "Server Message!", "Pink", ICON.PH, 1.19, 0.54, 0.13)
	local B = W.Body
	txt(B, "Headline", "Big update is coming this weekend!", 0.5, 0.07, 0.92, 0.11, { Max = 24 })
	local well = K.Inset{ Name = "Message", Style = "Dark", Size = UDim2.fromScale(0.86, 0.58), Position = UDim2.fromScale(0.5, 0.46), Parent = B }
	local m = txt(well, "Text", "New worlds, new pets and a weekend event with x2 coins for everyone.\n\nThanks for playing! Join our community to vote for the next update.",
		0.5, 0.5, 0.9, 0.86, { Weight = "Bold", Max = 16 })
	m.TextWrapped = true
	btn(B, "OkBtn", "Ok!", "Ocean", 0.5, 0.88, 0.4, 0.15)
end

-- 5. Stats: icon + label left, value right, one row per stat.
do
	local W = panel("Stats", "Stats", "Ocean", ICON.PH, 0.99, 0.6, 0.13)
	local B = W.Body
	local list = holder(B, "List", 0.5, 0.5, 1, 1) vlist(list, 0.03)
	for i, s in { { ICON.Coin, "Coins Earned:", "21.67B" }, { ICON.Dice, "Spins Used:", "5,674" }, { ICON.Rocket, "Rounds Won:", "213" },
		{ "rbxassetid://79390006749709", "Robux Spent:", "5,453" }, { ICON.Clock, "Time Played:", "12:10:11" } } do
		local row = K.Inset{ Name = "Stat" .. i, Style = "Dark", Size = UDim2.fromScale(1, 0.17), Parent = list } row.LayoutOrder = i
		local ic = Instance.new("ImageLabel") ic.Name = "Icon" ic.BackgroundTransparency = 1 ic.Image = s[1] ic.Size = UDim2.fromScale(0.7, 0.7)
		ic.SizeConstraint = Enum.SizeConstraint.RelativeYY ic.Position = UDim2.fromScale(0.04, 0.5) ic.AnchorPoint = Vector2.new(0, 0.5) ic.ZIndex = 4 ic.Parent = row
		txt(row, "Label", s[2], 0.17, 0.5, 0.5, 0.5, { AlignX = "Left", Anchor = Vector2.new(0, 0.5), Max = 24 })
		txt(row, "Value", s[3], 0.95, 0.5, 0.35, 0.5, { AlignX = "Right", Anchor = Vector2.new(1, 0.5), Max = 24 })
	end
end

-- 6. Rarity bar (HUD strip at the top): rarity tiles with names, the current one carries the item icon.
do
	local bar = K.Inset{ Name = "RarityBar", Style = "Dark", Size = UDim2.fromScale(0.5, 0.09), Position = UDim2.fromScale(0.5, 0.075), Parent = gui }
	bar.Visible = false table.insert(windows, bar)
	local a = Instance.new("UIAspectRatioConstraint") a.AspectRatio = 8 a.Parent = bar
	local strip = holder(bar, "Tiles", 0.5, 0.64, 0.97, 0.62) hlist(strip, 0.006)
	for i, r in { { "Common", "Grey" }, { "Rare", "Cyan" }, { "Epic", "Purple" }, { "Legend", "Amber" }, { "Mythic", "Pink" },
		{ "Godly", "Orange" }, { "Secret", "BrightGrey" }, { "Divine", "Rainbow" }, { "Hacked", "Lime" }, { "OG", "Red" } } do
		local t = K.Surface{ Name = r[1], Color = r[2], Bevel = 0.06, Size = UDim2.fromScale(0.094, 1), Parent = strip } t.LayoutOrder = i
		noStuds(t)
		txt(t, "Name", r[1], 0.5, -0.25, 1.1, 0.36, { Max = 14, Z = 6 }) -- name sits above its tile, inside the bar
		if r[1] == "Legend" then
			local ic = Instance.new("ImageLabel") ic.Name = "Current" ic.BackgroundTransparency = 1 ic.Image = ICON.PH ic.Size = UDim2.fromScale(0.75, 0.75)
			ic.SizeConstraint = Enum.SizeConstraint.RelativeYY ic.Position = UDim2.fromScale(0.5, 0.5) ic.AnchorPoint = Vector2.new(0.5, 0.5) ic.ZIndex = 6 ic.Parent = t
		end
	end
end

for _, w in windows do K.WithVisible(w, function() K.FinalizeStuds(w) end) end
return "AkieDevBatch2 built: " .. #windows
