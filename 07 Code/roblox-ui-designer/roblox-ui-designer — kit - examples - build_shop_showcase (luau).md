---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/kit/examples/build_shop_showcase.luau"
lines: 132
---
> Код из `rstudio-skills/roblox-ui-designer/kit/examples/build_shop_showcase.luau` (2026-12-06, 62ff3a5, 132 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```lua
-- Robux Shop showcase (Studs theme, Bespoke layout). Run in Studio edit mode with execute_luau.
-- Builds StarterGui.ShopShowcase (pre-made frame) + LocalScript ShopShowcaseController (UIMotion).
-- Needs ReplicatedStorage.Modules.UIKit and UIMotion. Recipe: reference/ux-patterns.md → "Robux Shop showcase".
local K = require(game.ReplicatedStorage.Modules.UIKit:Clone())
K.SetTheme("Studs")
local SG = game.StarterGui
local old = SG:FindFirstChild("ShopShowcase") if old then old:Destroy() end
local gui = Instance.new("ScreenGui") gui.Name = "ShopShowcase" gui.IgnoreGuiInset = true gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling gui.ResetOnSpawn = false gui.Parent = SG

local ICON = { Coin = "rbxassetid://78815215542894", Potion = "rbxassetid://120978487621508", Rocket = "rbxassetid://136820448140013", Magnet = "rbxassetid://106217452184846", Shoe = "rbxassetid://107828222124868", Dice = "rbxassetid://120761386242490", Clock = "rbxassetid://71375269602278" }
local R = utf8.char(0xE002)
local function price(actual)
	local fake = math.floor(actual * 1.1 / 10 + 0.5) * 10 - 1
	if fake <= actual then fake = actual + math.max(1, math.floor(actual * 0.1 + 0.5)) end
	return ('<font color="#D8D8D8" transparency="0.2"><s>%s%d</s></font>  %s%d'):format(R, fake, R, actual)
end
local function icon(img, parent, size, pos, rays)
	if rays then K.Sunray{ Size = UDim2.fromScale(size.X.Scale * 1.7, size.Y.Scale * 1.7), Position = pos, Transparency = 0.35, Parent = parent }.SizeConstraint = Enum.SizeConstraint.RelativeYY end
	local i = Instance.new("ImageLabel") i.Name = "Icon" i.BackgroundTransparency = 1 i.Image = img i.Size = size i.Position = pos i.AnchorPoint = Vector2.new(0.5, 0.5) i.SizeConstraint = Enum.SizeConstraint.RelativeYY i.ZIndex = 3 i.Parent = parent
	return i
end
local function noStuds(o) for _, d in o:GetDescendants() do if d.Name == "Studs" then d:Destroy() end end end
local function row(name, aspect, order, parent)
	local f = Instance.new("Frame") f.Name = name f.BackgroundTransparency = 1 f.Size = UDim2.fromScale(1, 1) f.LayoutOrder = order
	local a = Instance.new("UIAspectRatioConstraint") a.AspectRatio = aspect a.DominantAxis = Enum.DominantAxis.Width a.Parent = f
	f.Parent = parent
	return f
end
local function hlist(parent, pad)
	local l = Instance.new("UIListLayout") l.FillDirection = Enum.FillDirection.Horizontal l.SortOrder = Enum.SortOrder.LayoutOrder l.Padding = UDim.new(pad, 0) l.HorizontalAlignment = Enum.HorizontalAlignment.Center l.VerticalAlignment = Enum.VerticalAlignment.Center l.Parent = parent
end
local function section(text, order, parent)
	local f = row("Title_" .. text, 14, order, parent)
	K.Text{ Name = "Label", Text = text, Max = 26, Stroke = 0.12, Size = UDim2.fromScale(0.5, 0.9), Parent = f }
end

local W = K.Panel{ Name = "Shop", Title = "Robux Shop", Color = "Secondary", Aspect = 1.45, HeaderHeight = 0.12, Margin = 0.02, Size = UDim2.fromScale(0.6, 0.82), Visible = true, Parent = gui }
noStuds(K.Button{ Name = "GiftBtn", Text = "Gift Shop", Color = "Premium", Bevel = 0.06, TextScale = 0.58, Size = UDim2.fromScale(0.2, 0.76), Position = UDim2.fromScale(0.905, 0.5), AnchorPoint = Vector2.new(1, 0.5), ZIndex = 3, Parent = W.Header })

local scroll = Instance.new("ScrollingFrame") scroll.Name = "List" scroll.Size = UDim2.fromScale(1, 1) scroll.BackgroundTransparency = 1 scroll.BorderSizePixel = 0 scroll.ScrollBarThickness = 6 scroll.ScrollBarImageColor3 = Color3.fromHex("#FFD23A") scroll.CanvasSize = UDim2.new() scroll.AutomaticCanvasSize = Enum.AutomaticSize.Y scroll.ScrollingDirection = Enum.ScrollingDirection.Y scroll.Parent = W.Body
local pad = Instance.new("UIPadding") pad.PaddingRight = UDim.new(0.02, 0) pad.PaddingLeft = UDim.new(0.006, 0) pad.PaddingTop = UDim.new(0.006, 0) pad.Parent = scroll
local list = Instance.new("UIListLayout") list.SortOrder = Enum.SortOrder.LayoutOrder list.Padding = UDim.new(0.012, 0) list.HorizontalAlignment = Enum.HorizontalAlignment.Center list.Parent = scroll

section("PACKS", 1, scroll)
local pack = K.Surface{ Name = "Card", Color = "Info", Bevel = 0.025, Size = UDim2.fromScale(1, 1), Parent = row("StarterPack", 3.1, 2, scroll) }
K.FancyText{ Name = "Title", Text = "STARTER PACK", Gradient = "TextGold", Max = 40, Size = UDim2.fromScale(0.56, 0.2), Position = UDim2.fromScale(0.035, 0.15), AnchorPoint = Vector2.new(0, 0.5), AlignX = "Left", ZIndex = 4, Parent = pack }
local tag = K.Inset{ Name = "Tag", Style = "Dark", Size = UDim2.fromScale(0.25, 0.16), Position = UDim2.fromScale(0.965, 0.14), Parent = pack } tag.AnchorPoint = Vector2.new(1, 0.5) tag.ZIndex = 3
K.Text{ Name = "Label", Text = "EPIC BUNDLE", Weight = "ExtraBold", Gradient = "TextPurple", Max = 22, Stroke = 0.12, Size = UDim2.fromScale(0.9, 0.7), ZIndex = 4, Parent = tag }
local items = Instance.new("Frame") items.Name = "Items" items.BackgroundTransparency = 1 items.Size = UDim2.fromScale(0.6, 0.6) items.Position = UDim2.fromScale(0.035, 0.27) items.ZIndex = 3 items.Parent = pack
hlist(items, 0.025)
for i, it in { { "Speed Potion", ICON.Potion }, { "Rocket", ICON.Rocket }, { "Coin Magnet", ICON.Magnet } } do
	K.Card{ Name = "Item" .. i, Rarity = "Epic", Title = it[1], Image = it[2], LayoutOrder = i, Parent = items }.Size = UDim2.fromScale(0.3, 1)
end
local buy = K.Button{ Name = "BuyBtn", Text = price(199), Color = "Primary", Bevel = 0.07, TextScale = 0.55, Size = UDim2.fromScale(0.3, 0.26), Position = UDim2.fromScale(0.81, 0.5), ZIndex = 4, Parent = pack }
buy.Title.RichText = true
K.FancyText{ Name = "OneTime", Text = "ONE TIME ONLY!", Gradient = "TextGold", Max = 24, Size = UDim2.fromScale(0.3, 0.13), Position = UDim2.fromScale(0.81, 0.73), ZIndex = 4, Parent = pack }
local timerRow = Instance.new("Frame") timerRow.Name = "Timer" timerRow.BackgroundTransparency = 1 timerRow.Size = UDim2.fromScale(0.3, 0.14) timerRow.Position = UDim2.fromScale(0.81, 0.28) timerRow.AnchorPoint = Vector2.new(0.5, 0.5) timerRow.ZIndex = 4 timerRow.Parent = pack
hlist(timerRow, 0.03)
icon(ICON.Clock, timerRow, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0)).LayoutOrder = 1
K.Text{ Name = "Label", Text = "Ends in 23:59:59", Weight = "ExtraBold", Max = 22, Stroke = 0.12, Size = UDim2.fromScale(0.82, 1), ZIndex = 4, Parent = timerRow }.LayoutOrder = 2
K.Text{ Name = "Footer", Text = "Owned items give Coins instead!", Weight = "Bold", Max = 18, Stroke = 0.14, Size = UDim2.fromScale(0.6, 0.1), Position = UDim2.fromScale(0.335, 0.92), ZIndex = 4, Parent = pack }

section("GAMEPASSES", 3, scroll)
local passes = { { "x2 Coins", "Double every coin you earn, forever!", "Secondary", ICON.Coin, 99 }, { "Fast Walk", "Run 50% faster in every world.", "Info", ICON.Shoe, 49 },
	{ "Lucky", "Better odds on every spin and egg.", "Upgrade", ICON.Dice, 149 }, { "Coin Magnet", "Pull coins from twice as far away.", "Primary", ICON.Magnet, 79 } }
for r = 0, 1 do
	local pr = row("PassRow" .. (r + 1), 4.2, 4 + r, scroll)
	hlist(pr, 0.02)
	for c = 1, 2 do
		local p = passes[r * 2 + c]
		local card = K.Surface{ Name = "Pass" .. (r * 2 + c), Color = p[3], Bevel = 0.04, Size = UDim2.fromScale(0.49, 1), LayoutOrder = c, Parent = pr }
		icon(p[4], card, UDim2.fromScale(0.56, 0.56), UDim2.fromScale(0.16, 0.5), true)
		K.Text{ Name = "Title", Text = p[1], Max = 30, Stroke = 0.12, AlignX = "Left", Size = UDim2.fromScale(0.62, 0.26), Position = UDim2.fromScale(0.34, 0.2), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 4, Parent = card }
		K.Text{ Name = "Perk", Text = p[2], Weight = "Bold", Max = 17, Stroke = 0.14, AlignX = "Left", Size = UDim2.fromScale(0.62, 0.3), Position = UDim2.fromScale(0.34, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 4, Parent = card }
		local b = K.Button{ Name = "BuyBtn", Text = price(p[5]), Color = "Primary", Bevel = 0.07, TextScale = 0.56, Size = UDim2.fromScale(0.42, 0.27), Position = UDim2.fromScale(0.955, 0.8), AnchorPoint = Vector2.new(1, 0.5), ZIndex = 4, Parent = card }
		b.Title.RichText = true noStuds(b)
	end
end

section("COINS", 6, scroll)
local cr = row("CoinRow", 3.3, 7, scroll)
hlist(cr, 0.02)
for i, t in { { "+2,500", "0% EXTRA", 49, "TextGold" }, { "+15,000", "25% EXTRA", 199, "TextGold" }, { "+80,000", "60% EXTRA", 799, "TextRainbow" } } do
	local card = K.Surface{ Name = "Coins" .. i, Color = "Primary", Bevel = 0.04, Size = UDim2.fromScale(0.32, 1), LayoutOrder = i, Parent = cr }
	local amount = K.Text{ Name = "Amount", Text = t[1], Gradient = "TextGold", Weight = "Heavy", Max = 34, Stroke = 0.12, StrokeColor = Color3.fromHex("#5A3200"), Size = UDim2.fromScale(0.9, 0.18), Position = UDim2.fromScale(0.5, 0.13), ZIndex = 4, Parent = card }
	icon(ICON.Coin, card, UDim2.fromScale(0.42, 0.42), UDim2.fromScale(0.5, 0.43), true)
	local tg = K.Inset{ Name = "Tag", Style = "Dark", Size = UDim2.fromScale(0.8, 0.13), Position = UDim2.fromScale(0.5, 0.7), Parent = card } tg.ZIndex = 3
	K.Text{ Name = "Label", Text = t[2], Weight = "ExtraBold", Gradient = t[4], Max = 20, Stroke = 0.12, Size = UDim2.fromScale(0.9, 0.8), ZIndex = 4, Parent = tg }
	local b = K.Button{ Name = "BuyBtn", Text = price(t[3]), Color = "Secondary", Bevel = 0.07, TextScale = 0.55, Size = UDim2.fromScale(0.84, 0.17), Position = UDim2.fromScale(0.5, 0.88), ZIndex = 4, Parent = card }
	b.Title.RichText = true noStuds(b)
end
row("Pad", 40, 8, scroll)
K.WithVisible(W.Frame, function() K.FinalizeStuds(W.Frame) end)

local ls = Instance.new("LocalScript")
ls.Name = "ShopShowcaseController"
ls.Source = [[
local UIMotion = require(game:GetService("ReplicatedStorage"):WaitForChild("Modules"):WaitForChild("UIMotion"))
UIMotion.Start()
local shop = script.Parent:WaitForChild("Shop")
local list = shop:WaitForChild("Body"):WaitForChild("List")
local pack = list:WaitForChild("StarterPack"):WaitForChild("Card")
local function cards()
	local out = {}
	for _, name in { "StarterPack", "PassRow1", "PassRow2", "CoinRow" } do
		local row = list:FindFirstChild(name)
		for _, c in row and row:GetDescendants() or {} do
			if c:IsA("Frame") and (c.Name == "Card" or c.Name:match("^Pass%d$") or c.Name:match("^Coins%d$") or c.Name:match("^Item%d$")) then table.insert(out, c) end
		end
	end
	return out
end
local function open()
	local all = cards()
	for _, c in all do UIMotion.Tween.SetLayer(c, "Scale", "Pop", 0) end
	UIMotion.Windows.Open("Shop")
	task.delay(0.15, function() UIMotion.Effects.Stagger(all, 0.04, function(c) UIMotion.Effects.Pop(c) end) end)
end
local rainbow = list.CoinRow.Coins3.Tag.Label:FindFirstChildOfClass("UIGradient")
if rainbow then UIMotion.Gradient.Scroll(rainbow, { Colors = "Rainbow", Direction = "Left", Speed = 0.35 }) end
pack.BuyBtn:SetAttribute("Pulse", 0.04)
task.spawn(function() while shop.Parent do task.wait(2.5) if shop.Visible then UIMotion.Effects.Shine(pack.BuyBtn) end end end)
local left = 24 * 3600 - 1
task.spawn(function() while shop.Parent do pack.Timer.Label.Text = string.format("Ends in %02d:%02d:%02d", left // 3600, left % 3600 // 60, left % 60) left -= 1 task.wait(1) end end)
shop.Header.CloseBtn.Activated:Connect(function() UIMotion.Windows.Close("Shop") task.delay(1.2, open) end)
shop.Visible = false
task.wait(1)
open()
]]
ls.Parent = gui
return "ShopShowcase built"
```
