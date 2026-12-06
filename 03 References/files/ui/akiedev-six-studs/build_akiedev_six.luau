-- Six simulator windows: AkieDev "Ultimate Cartoon UI Pack" LAYOUTS, look = Studs theme (owner rule:
-- references give the layout only). Run in Studio edit mode with execute_luau. Needs ReplicatedStorage.Modules.UIKit.
-- Builds StarterGui.AkieDevSix with: DontLeaveGift, WelcomeBack, SummonWeather, FuseMachine, FriendRewards,
-- CommunityRewards (all Visible = false). Generic placeholder content (no game items). Vault note:
-- studio-brain "03 References/AkieDev — шесть окон в теме Studs.md".
local K = require(game.ReplicatedStorage.Modules.UIKit:Clone())
K.SetTheme("Studs")
local SG = game.StarterGui
local old = SG:FindFirstChild("AkieDevSix") if old then old:Destroy() end
local gui = Instance.new("ScreenGui") gui.Name = "AkieDevSix" gui.IgnoreGuiInset = true gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling gui.ResetOnSpawn = false gui.Enabled = false gui.Parent = SG

local ICON = { Coin = "rbxassetid://78815215542894", Clock = "rbxassetid://71375269602278", Potion = "rbxassetid://120978487621508",
	Dice = "rbxassetid://120761386242490", Cloud = "rbxassetid://113013849044113", PH = "rbxassetid://121789793513013" }
local R = utf8.char(0xE002)
local function price(actual)
	local fake = math.floor(actual * 1.1 / 10 + 0.5) * 10 - 1
	if fake <= actual then fake = actual + math.max(1, math.floor(actual * 0.1 + 0.5)) end
	return ('<font color="#D8D8D8" transparency="0.2"><s>%s%d</s></font>  %s%d'):format(R, fake, R, actual)
end
local function noStuds(o) for _, d in o:GetDescendants() do if d.Name == "Studs" then d:Destroy() end end return o end
local function img(parent, image, size, pos, rays, z)
	if rays then
		local s = K.Sunray{ Size = UDim2.fromScale(size * 1.8, size * 1.8), Position = pos, Transparency = 0.35, Parent = parent }
		s.SizeConstraint = Enum.SizeConstraint.RelativeYY s.ZIndex = (z or 3) - 1
	end
	local i = Instance.new("ImageLabel") i.Name = "Icon" i.BackgroundTransparency = 1 i.Image = image
	i.Size = UDim2.fromScale(size, size) i.Position = pos i.AnchorPoint = Vector2.new(0.5, 0.5)
	i.SizeConstraint = Enum.SizeConstraint.RelativeYY i.ZIndex = z or 3 i.Parent = parent
	return i
end
local function txt(parent, name, text, x, y, w, h, opt)
	opt = opt or {}
	return K.Text{ Name = name, Text = text, Weight = opt.Weight or "Heavy", Max = opt.Max or 28, Stroke = opt.Stroke or 0.12,
		Gradient = opt.Gradient, Color = opt.Color, AlignX = opt.AlignX, Size = UDim2.fromScale(w, h), Position = UDim2.fromScale(x, y),
		AnchorPoint = opt.Anchor or Vector2.new(0.5, 0.5), ZIndex = opt.Z or 4, Parent = parent }
end
local function btn(parent, name, text, color, x, y, w, h, opt)
	opt = opt or {}
	local b = K.Button{ Name = name, Text = text, Subtext = opt.Subtext, Color = color, Bevel = 0.07, TextScale = opt.TextScale or 0.56,
		Size = UDim2.fromScale(w, h), Position = UDim2.fromScale(x, y), ZIndex = opt.Z or 4, Parent = parent }
	if opt.Subtext then for _, c in b:GetDescendants() do if c:IsA("TextLabel") then c.RichText = true end end end
	if not opt.Studs then noStuds(b) end
	return b
end
local function hlist(parent, pad)
	local l = Instance.new("UIListLayout") l.FillDirection = Enum.FillDirection.Horizontal l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(pad, 0) l.HorizontalAlignment = Enum.HorizontalAlignment.Center l.VerticalAlignment = Enum.VerticalAlignment.Center l.Parent = parent
end
local function vlist(parent, pad)
	local l = Instance.new("UIListLayout") l.SortOrder = Enum.SortOrder.LayoutOrder l.Padding = UDim.new(pad, 0)
	l.HorizontalAlignment = Enum.HorizontalAlignment.Center l.VerticalAlignment = Enum.VerticalAlignment.Center l.Parent = parent
end
local function holder(parent, name, x, y, w, h)
	local f = Instance.new("Frame") f.Name = name f.BackgroundTransparency = 1 f.Size = UDim2.fromScale(w, h)
	f.Position = UDim2.fromScale(x, y) f.AnchorPoint = Vector2.new(0.5, 0.5) f.ZIndex = 3 f.Parent = parent
	return f
end
local function cards(parent, n, rarity, title)
	for i = 1, n do
		local c = K.Card{ Name = "Item" .. i, Rarity = rarity, Title = title, Image = ICON.PH, LayoutOrder = i, Parent = parent }
		c.Size = UDim2.fromScale(1, 1) c.SizeConstraint = Enum.SizeConstraint.RelativeYY
	end
end
local windows = {}
local function panel(name, title, color, icon, aspect, h, headerH)
	local W = K.Panel{ Name = name, Title = title, Color = color, Icon = icon, Aspect = aspect, HeaderHeight = headerH or 0.15,
		Margin = 0.03, Size = UDim2.fromScale(0.9, h), Position = UDim2.fromScale(0.5, 0.5), Visible = false, Parent = gui }
	table.insert(windows, W.Frame)
	return W
end

-- 1. Don't Leave gift: title, reward on rays, one Claim.
do
	local W = panel("DontLeaveGift", "Gift", "Amber", ICON.PH, 0.92, 0.42, 0.18)
	local B = W.Body
	txt(B, "Title", "MYSTERY BOX!", 0.5, 0.09, 0.9, 0.15, { Max = 34 })
	img(B, ICON.Dice, 0.5, UDim2.fromScale(0.5, 0.47), true)
	btn(B, "ClaimBtn", "Claim", "Primary", 0.5, 0.88, 0.62, 0.17)
end

-- 2. Welcome back (offline earnings): label, reward on rays, amount, Robux x10 + free claim.
do
	local W = panel("WelcomeBack", "Welcome Back!", "Ocean", ICON.Clock, 1.14, 0.56, 0.14)
	local B = W.Body
	txt(B, "Title", "Offline Earnings:", 0.5, 0.07, 0.8, 0.12, { Max = 32 })
	img(B, ICON.Coin, 0.4, UDim2.fromScale(0.5, 0.38), true)
	local amt = holder(B, "Amount", 0.5, 0.66, 0.4, 0.12) hlist(amt, 0.02)
	img(amt, ICON.Coin, 1, UDim2.fromScale(0, 0)).LayoutOrder = 1
	local a = txt(amt, "Label", "3.6K", 0, 0, 0.3, 1, { Gradient = "TextMoney", Weight = "ExtraBold", Max = 34 }) a.LayoutOrder = 2 a.AnchorPoint = Vector2.new(0, 0)
	a.TextXAlignment = Enum.TextXAlignment.Left
	btn(B, "Claim10Btn", "Claim x10", "Premium", 0.32, 0.88, 0.5, 0.2, { Subtext = price(59), Studs = true })
	btn(B, "ClaimBtn", "Claim!", "Primary", 0.77, 0.88, 0.36, 0.15)
end

-- 3. Summon weather: event list left, details right (description, required items, duration, purchase).
do
	local W = panel("SummonWeather", "Summon Weather", "Violet", ICON.Cloud, 1.16, 0.54, 0.13)
	local B = W.Body
	local left = K.Inset{ Name = "Events", Style = "Dark", Size = UDim2.fromScale(0.3, 1), Position = UDim2.fromScale(0.15, 0.5), Parent = B }
	txt(left, "Title", "Weather", 0.5, 0.07, 0.9, 0.09, { Max = 26 })
	local list = holder(left, "List", 0.5, 0.56, 0.86, 0.84) vlist(list, 0.025)
	for i, e in { { "Gold Event", "Amber" }, { "Rain Event", "Ocean" }, { "Lava Event", "Red" }, { "Storm Event", "Lime" }, { "Void Event", "Purple" } } do
		local b = K.Button{ Name = "Event" .. i, Text = e[1], Subtext = "10:00:00", Color = e[2], Bevel = 0.07, TextScale = 0.5,
			Size = UDim2.fromScale(1, 0.18), LayoutOrder = i, ZIndex = 4, Parent = list }
		noStuds(b)
	end
	local right = K.Inset{ Name = "Details", Style = "Dark", Size = UDim2.fromScale(0.68, 1), Position = UDim2.fromScale(0.66, 0.5), Parent = B }
	txt(right, "EventName", "Rain Event", 0.5, 0.07, 0.9, 0.1, { Max = 30 })
	txt(right, "Desc", "75% chance to get the WET bonus", 0.5, 0.16, 0.92, 0.07, { Weight = "Bold", Max = 18 })
	txt(right, "Rare", "0.01% chance for a rare drop in the sky area", 0.5, 0.235, 0.92, 0.06, { Weight = "Bold", Max = 15, Color = Color3.fromHex("#B8C4D6") })
	txt(right, "ReqTitle", "Items required", 0.5, 0.34, 0.9, 0.08, { Max = 24 })
	-- cards are sized by height (RelativeYY): the row height must leave 4 cards + gaps inside the width
	local req = holder(right, "Required", 0.5, 0.54, 0.94, 0.19) hlist(req, 0.03)
	cards(req, 4, "Common", "Item")
	txt(right, "Duration", "Weather Duration [30M]", 0.5, 0.75, 0.9, 0.07, { Weight = "ExtraBold", Max = 20 })
	btn(right, "PurchaseBtn", "Purchase", "Primary", 0.5, 0.88, 0.42, 0.13)
end

-- 4. Fuse machine: input row, arrow, result row, craft time bar, Craft.
do
	local W = panel("FuseMachine", "Fuse Machine", "Ocean", ICON.Potion, 1.08, 0.58, 0.13)
	local B = W.Body
	for r, y in { 0.15, 0.48 } do
		local row = K.Inset{ Name = "Row" .. r, Style = "Dark", Size = UDim2.fromScale(0.96, 0.26), Position = UDim2.fromScale(0.5, y), Parent = B }
		local g = holder(row, "Items", 0.5, 0.5, 0.96, 0.84) hlist(g, 0.02)
		cards(g, 5, r == 1 and "Rare" or "Epic", "Item")
	end
	txt(B, "Arrow", utf8.char(0x25BC), 0.5, 0.315, 0.12, 0.08, { Max = 44 })
	local bar = K.Inset{ Name = "CraftTime", Style = "Dark", Size = UDim2.fromScale(0.96, 0.09), Position = UDim2.fromScale(0.5, 0.7), Parent = B }
	txt(bar, "Label", "Craft Time: 15M", 0.5, 0.5, 0.8, 0.75, { Weight = "ExtraBold", Max = 20 })
	btn(B, "CraftBtn", "Craft!", "Primary", 0.5, 0.88, 0.34, 0.13)
end

-- 5. Friend rewards: reward banner, task text, 3 per-friend timer bars, Invite.
do
	local W = panel("FriendRewards", "Friend Rewards", "Ocean", ICON.PH, 1.08, 0.58, 0.13)
	local B = W.Body
	local ban = K.Surface{ Name = "Reward", Color = "Amber", Bevel = 0.04, Size = UDim2.fromScale(0.9, 0.15), Position = UDim2.fromScale(0.5, 0.1), Parent = B }
	img(ban, ICON.PH, 0.8, UDim2.fromScale(0.1, 0.5), false, 4)
	txt(ban, "Title", "Mythic Reward!", 0.2, 0.5, 0.75, 0.6, { AlignX = "Left", Anchor = Vector2.new(0, 0.5), Max = 30 })
	txt(B, "Task", "Get a few friends to play with you for a super cool reward", 0.5, 0.27, 0.86, 0.13, { Weight = "ExtraBold", Max = 22 })
	-- the round badge sticks out left of the bar: keep the list narrower and shifted right
	local list = holder(B, "Friends", 0.53, 0.57, 0.84, 0.46) vlist(list, 0.09)
	for i = 1, 3 do
		local p = K.ProgressBar{ Name = "Friend" .. i, Fill = 0.8, Color = "Primary", Text = "8/10 Minutes", Icon = ICON.PH, Size = UDim2.fromScale(1, 0.22), LayoutOrder = i, Parent = list }
		p.ZIndex = 4
	end
	btn(B, "InviteBtn", "Invite", "Primary", 0.5, 0.88, 0.34, 0.13)
end

-- 6. Community rewards: instructions + username box + Verify left, free reward tile right.
do
	local W = panel("CommunityRewards", "Community Rewards", "Ocean", ICON.PH, 1.66, 0.42, 0.15)
	local B = W.Body
	txt(B, "Info", "Join our community server through the invite link on our game page", 0.04, 0.32, 0.6, 0.5,
		{ AlignX = "Left", Anchor = Vector2.new(0, 0.5), Max = 26, Weight = "ExtraBold" })
	local box = K.Inset{ Name = "UsernameBox", Style = "Dark", Size = UDim2.fromScale(0.34, 0.22), Position = UDim2.fromScale(0.21, 0.8), Parent = B }
	local tb = Instance.new("TextBox") tb.Name = "Input" tb.BackgroundTransparency = 1 tb.Size = UDim2.fromScale(0.9, 0.7)
	tb.Position = UDim2.fromScale(0.5, 0.5) tb.AnchorPoint = Vector2.new(0.5, 0.5) tb.Text = "" tb.PlaceholderText = "Username"
	tb.PlaceholderColor3 = Color3.fromHex("#8A96A8") tb.TextColor3 = Color3.new(1, 1, 1) tb.FontFace = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold)
	tb.TextScaled = true tb.ClearTextOnFocus = false tb.ZIndex = 5 tb.Parent = box
	local c = Instance.new("UITextSizeConstraint") c.MaxTextSize = 22 c.Parent = tb
	btn(B, "VerifyBtn", "Verify!", "Primary", 0.5, 0.8, 0.2, 0.22)
	B.ClipsDescendants = true -- the sunray behind the tile must not leave the window
	local ray = K.Sunray{ Name = "Sunray", Size = UDim2.fromScale(0.85, 0.85), Position = UDim2.fromScale(0.82, 0.4), Transparency = 0.35, Parent = B }
	ray.SizeConstraint = Enum.SizeConstraint.RelativeYY ray.ZIndex = 2
	local tile = K.Card{ Name = "RewardTile", Rarity = "Legendary", Title = "Free Reward", Image = ICON.PH, Parent = B }
	tile.Size = UDim2.fromScale(0.62, 0.62) tile.SizeConstraint = Enum.SizeConstraint.RelativeYY tile.Position = UDim2.fromScale(0.82, 0.4) tile.AnchorPoint = Vector2.new(0.5, 0.5)
	local st = K.Sticker{ Name = "OP", Text = "OP", Gradient = "TextPink", Rotation = -12, Size = UDim2.fromScale(0.14, 0.18), Position = UDim2.fromScale(0.7, 0.1), Parent = B }
	st.ZIndex = 6 st:SetAttribute("Wobble", 4)
	K.FancyText{ Name = "Free", Text = "FREE", Gradient = "TextLime", Max = 30, Size = UDim2.fromScale(0.25, 0.16), Position = UDim2.fromScale(0.82, 0.86), ZIndex = 5, Parent = B }
end

for _, w in windows do K.WithVisible(w, function() K.FinalizeStuds(w) end) end
return "AkieDevSix built: " .. #windows .. " windows"
