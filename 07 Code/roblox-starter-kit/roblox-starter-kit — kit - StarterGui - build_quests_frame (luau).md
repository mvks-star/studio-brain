---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/kit/StarterGui/build_quests_frame.luau"
lines: 257
---
> Код из `rstudio-skills/roblox-starter-kit/kit/StarterGui/build_quests_frame.luau` (2026-12-06, 62ff3a5, 257 строк). Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

```lua
local StarterGui = game:GetService("StarterGui")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cfg = require(ReplicatedStorage.Kit.QuestsConfig:Clone())
local SCROLL = Cfg.Window and Cfg.Window.Scroll == true

local STUDS = "rbxassetid://82443028083298"
local SLASH = "rbxassetid://112589768271794"
local BADGE = "rbxassetid://101205481944380"
local BADGE_ICON = "rbxassetid://101337061814603"
local GOTHAM = "rbxasset://fonts/families/GothamSSm.json"
local HEAVY = Font.new(GOTHAM, Enum.FontWeight.Heavy, Enum.FontStyle.Normal)
local EXTRA = Font.new(GOTHAM, Enum.FontWeight.ExtraBold, Enum.FontStyle.Normal)
local WHITE = Color3.new(1, 1, 1)
local BLACK = Color3.new(0, 0, 0)
local MITER = Enum.LineJoinMode.Miter

local RGB = Color3.fromRGB
local U2 = UDim2.new

local function CS(a, b, c)
	if c then
		return ColorSequence.new({ ColorSequenceKeypoint.new(0, a), ColorSequenceKeypoint.new(0.5, b), ColorSequenceKeypoint.new(1, c) })
	end
	return ColorSequence.new({ ColorSequenceKeypoint.new(0, a), ColorSequenceKeypoint.new(1, b) })
end

local RED = CS(RGB(255, 119, 0), RGB(255, 60, 0), RGB(213, 0, 0))
local GREEN = CS(RGB(255, 246, 0), RGB(60, 255, 0), RGB(15, 181, 0))
local GREY = CS(RGB(211, 211, 211), RGB(186, 186, 186), RGB(112, 112, 112))
local GOLD = CS(RGB(255, 246, 0), RGB(255, 195, 0), RGB(213, 114, 0))
local CYAN = CS(RGB(0, 255, 242), RGB(0, 208, 255), RGB(0, 142, 213))
local PINK = CS(RGB(255, 0, 251), RGB(204, 0, 255), RGB(136, 0, 181))
local BAR = CS(RGB(208, 255, 0), RGB(51, 255, 0), RGB(38, 191, 0))
local HEADER = CS(RGB(255, 137, 3), RGB(231, 74, 2))
local SHINE = CS(RGB(255, 244, 179), WHITE)
local PRICE = CS(RGB(255, 255, 82), RGB(221, 111, 0))

local function new(class: string, name: string, props: { [string]: any }?, children: { Instance }?): Instance
	local i = Instance.new(class)
	i.Name = name
	if i:IsA("GuiObject") then
		i.AnchorPoint = Vector2.new(0.5, 0.5)
		i.BackgroundColor3 = WHITE
		i.BorderSizePixel = 0
	end
	if i:IsA("TextLabel") then
		i.BackgroundTransparency = 1
		i.FontFace = HEAVY
		i.TextColor3 = WHITE
		i.TextScaled = true
		i.TextWrapped = true
	end
	if i:IsA("UIStroke") then
		i.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
		i.Color = BLACK
	end
	if i:IsA("UIGradient") then
		i.Rotation = 90
	end
	for k, v in props or {} do
		(i :: any)[k] = v
	end
	for _, c in children or {} do
		c.Parent = i
	end
	return i
end

local function stroke(t: number, miter: boolean?)
	return new("UIStroke", "UIStroke", { Thickness = t, LineJoinMode = if miter then MITER else Enum.LineJoinMode.Round })
end

local function shine(t: number)
	return new("UIStroke", "UIStroke", { Color = WHITE, Thickness = t, Transparency = 0.65 }, { new("UIGradient", "UIGradient", { Color = SHINE }) })
end

local function grad(name: string, color: ColorSequence, enabled: boolean?)
	return new("UIGradient", name, { Color = color, Enabled = enabled ~= false })
end

local function studs(w: number, h: number)
	return new("CanvasGroup", "BG", { Size = U2(1, 0, 1, 0), Position = U2(0.5, 0, 0.5, 0), BackgroundTransparency = 1 }, {
		new("ImageLabel", "Studs", { Size = U2(w, 0, h, 0), Position = U2(0.5, 0, 0.5, 0), BackgroundTransparency = 1, Image = STUDS, ScaleType = Enum.ScaleType.Fit }),
	})
end

local function label(name: string, text: string, size: UDim2, pos: UDim2, strokeT: number, props: { [string]: any }?, extra: { Instance }?)
	local kids = { stroke(strokeT) }
	for _, e in extra or {} do
		table.insert(kids, e)
	end
	local p = { Text = text, Size = size, Position = pos }
	for k, v in props or {} do
		p[k] = v
	end
	return new("TextLabel", name, p, kids)
end

local function badge(size: UDim2, pos: UDim2, ratio: number, z: number?)
	return new("ImageLabel", "Warning", { Size = size, Position = pos, BackgroundTransparency = 1, Visible = false, ZIndex = z or 1, Image = BADGE }, {
		new("ImageLabel", "Icon", { Size = U2(0.5, 0, 0.833333, 0), Position = U2(0.5, 0, 0.35, 0), BackgroundTransparency = 1, Rotation = 4, Image = BADGE_ICON, ScaleType = Enum.ScaleType.Fit }),
		new("UIAspectRatioConstraint", "UIAspectRatioConstraint", { AspectRatio = ratio }),
	})
end

local function button(name: string, o)
	local kids = {
		new("Frame", "Container", { Size = U2(1, 0, 1, 0), Position = U2(0.5, 0, 0.5, 0), BackgroundTransparency = 1 }, { shine(o.Shine), stroke(o.Stroke) }),
		label(o.LabelName or "Title", o.Text, U2(1, 0, o.TextH, 0), U2(0.5, 0, 0.5, 0), o.TextStroke, { ZIndex = 2 }),
		studs(o.StudsW, o.StudsH),
	}
	for _, g in o.Gradients do
		table.insert(kids, g)
	end
	if o.Badge then
		table.insert(kids, o.Badge)
	end
	return new("TextButton", name, {
		Size = o.Size, Position = o.Position, AnchorPoint = o.Anchor or Vector2.new(0.5, 0.5), LayoutOrder = o.Order or 0,
		Text = "", TextTransparency = 1,
	}, kids)
end

local function questRow()
	return new("Frame", "Template", { Size = U2(0.96184, 0, 0.28, 0), Position = U2(0.5, 0, 0.271062, 0), BackgroundTransparency = 0.95, LayoutOrder = 1, Visible = false }, {
		new("UIStroke", "UIStroke", { Color = WHITE, Thickness = 0.03, Transparency = 0.9, LineJoinMode = MITER }),
		stroke(0.04, true),
		new("Frame", "ProgressBar", { Size = U2(0.764228, 0, 0.285714, 0), Position = U2(0.400032, 0, 0.71, 0), BackgroundColor3 = BLACK, BackgroundTransparency = 0.5 }, {
			stroke(0.12, true),
			new("Frame", "Progress", { Size = U2(0.5, 0, 1, 0), Position = U2(0, 0, 0.5, 0), AnchorPoint = Vector2.new(0, 0.5) }, {
				grad("UIGradient", BAR),
				stroke(0.12, true),
				studs(2.74468, 20),
			}),
			label("NumberLabel", "15/20", U2(1, 0, 1, 0), U2(0.5, 0, 0.5, 0), 0.08),
		}),
		label("QuestName", "Quest Name", U2(0.764869, 0, 0.321429, 0), U2(0.399711, 0, 0.285, 0), 0.1, { TextXAlignment = Enum.TextXAlignment.Left }),
		button("ClaimBtn", {
			Size = U2(0.186992, 0, 0.428571, 0), Position = U2(0.89, 0, 0.65, 0), Shine = 0.08, Stroke = 0.1,
			Text = "$250", TextH = 0.666667, TextStroke = 0.11, StudsW = 5.6087, StudsH = 13.3333,
			Gradients = { grad("EnabledGradient", GREEN, false), grad("DisabledGradient", GREY) },
			Badge = badge(U2(0.225227, 0, 0.906059, 0), U2(0.947703, 0, 0.0927747, 0), 0.973379, 3),
		}),
		grad("UIGradient", GOLD, false),
	})
end

local function questList(name: string, visible: boolean)
	local props = { Size = U2(0.990826, 0, 0.694866, 0), Position = U2(0.5, 0, 0.312015, 0), AnchorPoint = Vector2.new(0.5, 0), BackgroundTransparency = 1, Visible = visible }
	local class = "Frame"
	if SCROLL then
		class = "ScrollingFrame"
		props.CanvasSize = U2(0, 0, 1, 0)
		props.ScrollingDirection = Enum.ScrollingDirection.Y
		props.ScrollBarThickness = 6
		props.ScrollBarImageColor3 = WHITE
		props.ScrollBarImageTransparency = 0.3
		props.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	end
	return new(class, name, props, {
		new("UIListLayout", "UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0.04, 0) }),
		new("UIPadding", "UIPadding", { PaddingTop = UDim.new(0.045, 0) }),
		questRow(),
	})
end

local function tab(name: string, text: string, color: ColorSequence, order: number)
	return button(name, {
		Size = U2(0.465359, 0, 1, 0), Position = U2(0.89, 0, 0.65, 0), Order = order, Shine = 0.075, Stroke = 0.075,
		Text = text, TextH = 0.55, TextStroke = 0.11, StudsW = 5.6087, StudsH = 9,
		Gradients = { grad("UIGradient", color) },
		Badge = badge(U2(0.117278, 0, 0.700579, 0), U2(0.969181, 0, 0.149103, 0), 1.12201),
	})
end

local function timer(name: string, visible: boolean)
	return label(name, "24:00:00", U2(1, 0, 0.417693, 0), U2(0.5, 0, 0.570249, 0), 0.12,
		{ LayoutOrder = 1, Visible = visible, TextXAlignment = Enum.TextXAlignment.Right }, { grad("UIGradient", RED) })
end

local header = new("Frame", "Header", { Size = U2(0.999552, 0, 0.146731, 0), Position = U2(0.499291, 0, 0, 0), AnchorPoint = Vector2.new(0.5, 0) }, {
	new("CanvasGroup", "BG", { Size = U2(1, 0, 1, 0), Position = U2(0.5, 0, 0.5, 0), BackgroundTransparency = 1 }, {
		new("ImageLabel", "Studs", { Size = U2(1, 0, 7.27273, 0), Position = U2(0.5, 0, 0.5, 0), BackgroundTransparency = 1, Image = STUDS, ScaleType = Enum.ScaleType.Fit }),
		new("ImageLabel", "Slash", { Size = U2(0.151163, 0, 2.72727, 0), Position = U2(0.0746761, 0, 0.602273, 0), BackgroundTransparency = 1, ZIndex = 2, Image = SLASH, ScaleType = Enum.ScaleType.Fit }),
	}),
	label("Title", "Quests", U2(0.5, 0, 0.545455, 0), U2(0.2695, 0, 0.5, 0), 0.08, { TextXAlignment = Enum.TextXAlignment.Left }),
	button("CloseBtn", {
		Size = U2(0.0852713, 0, 1, 0), Position = U2(1, 0, 0.5, 0), Anchor = Vector2.new(1, 0.5), Shine = 0.05, Stroke = 0.05,
		LabelName = "Icon", Text = "X", TextH = 0.545455, TextStroke = 0.08, StudsW = 11.7273, StudsH = 7.27273,
		Gradients = { grad("UIGradient", RED) },
	}),
	stroke(0.06),
	shine(0.05),
	new("Frame", "ResetTimer", { Size = U2(0.5, 0, 0.991826, 0), Position = U2(0.65, 0, 0.495913, 0), BackgroundTransparency = 1 }, {
		label("Title", "Daily Quests Reset In:", U2(1, 0, 0.341321, 0), U2(0.5, 0, 0.170661, 0), 0.12, { FontFace = EXTRA, TextXAlignment = Enum.TextXAlignment.Right }),
		timer("DailyTimer", true),
		timer("WeeklyTimer", false),
		new("UIListLayout", "UIListLayout", { VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0.05, 0) }),
	}),
	grad("UIGradient", HEADER),
})

local tabs = new("Frame", "TabBtns", { Size = U2(0.999552, 0, 0.121433, 0), Position = U2(0, 0, 0.249612, 0), AnchorPoint = Vector2.new(0, 0.5), BackgroundTransparency = 1 }, {
	new("UIListLayout", "UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0.025, 0) }),
	tab("DailyBtn", "DAILY", CYAN, 0),
	tab("WeeklyBtn", "WEEKLY", PINK, 1),
})

local claimAll = new("Frame", "ClaimAll", { Size = U2(1.00052, 0, 0.161911, 0), Position = U2(0.5, 0, 1.12, 0), BackgroundColor3 = BLACK, BackgroundTransparency = 0.5 }, {
	new("UIStroke", "UIStroke", { Color = WHITE, Thickness = 0.05, Transparency = 0.9, LineJoinMode = MITER }),
	stroke(0.05, true),
	label("Title", "Instantly Complete All Quests?", U2(0.727713, 0, 0.364583, 0), U2(0.38, 0, 0.285, 0), 0.1, { TextXAlignment = Enum.TextXAlignment.Left }, { grad("UIGradient", PRICE) }),
	label("Price", utf8.char(0xE002) .. " 99", U2(0.727713, 0, 0.3125, 0), U2(0.38, 0, 0.72, 0), 0.1, { TextXAlignment = Enum.TextXAlignment.Left }, { grad("UIGradient", GREEN) }),
	button("PurchaseBtn", {
		Size = U2(0.186992, 0, 0.583333, 0), Position = U2(0.888, 0, 0.5, 0), Shine = 0.08, Stroke = 0.085,
		Text = "Purchase", TextH = 0.666667, TextStroke = 0.11, StudsW = 5.6087, StudsH = 13.3333,
		Gradients = { grad("EnabledGradient", GREEN), grad("DisabledGradient", GREY, false) },
	}),
	grad("UIGradient", GOLD, false),
})

local window = new("Frame", "QuestsFrame", {
	Size = U2(0.5375, 0, 0.549, 0), Position = U2(0.5, 0, 0.47727, 0), BackgroundColor3 = BLACK, BackgroundTransparency = 0.5, Visible = false, ZIndex = 0,
}, {
	new("UIStroke", "UIStroke", { Color = WHITE, Thickness = 0.007, Transparency = 0.75 }),
	stroke(0.008),
	header,
	tabs,
	questList("DailyQuests", true),
	questList("WeeklyQuests", false),
	claimAll,
})

local gui = new("ScreenGui", "Quests", {
	IgnoreGuiInset = true, ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, ResetOnSpawn = false,
}, { window })

local uikit = ReplicatedStorage:FindFirstChild("Modules") and ReplicatedStorage.Modules:FindFirstChild("UIKit")
if uikit then
	local K = require(uikit:Clone())
	K.SetTheme("Studs")
	local open = K.HUDTile({ Name = "Open", Text = "Quests", Glyph = "Q", Color = "Ocean", Size = UDim2.fromScale(0.1, 0.1), Parent = gui })
	open.SizeConstraint = Enum.SizeConstraint.RelativeYY
	open.AnchorPoint = Vector2.new(0, 0.5)
	open.Position = UDim2.fromScale(0.015, 0.63)
	badge(U2(0.32, 0, 0.32, 0), U2(0.92, 0, 0.08, 0), 1.12201, 12).Parent = open
	K.FinalizeStuds(open)
end

local old = StarterGui:FindFirstChild("Quests")
if old then
	old:Destroy()
end
gui.Parent = StarterGui
return "built Quests (CTA frame" .. (if SCROLL then ", scroll" else "") .. ")"
```
