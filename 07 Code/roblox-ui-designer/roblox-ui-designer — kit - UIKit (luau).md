---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/kit/UIKit.luau"
lines: 1314
---
> Код из `rstudio-skills/roblox-ui-designer/kit/UIKit.luau` (2026-12-06, 62ff3a5, 1314 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIKit — "Studs" style UI builder + runtime helpers for Roblox.
	Part of the roblox-ui-designer skill (~/.claude/skills/roblox-ui-designer).

	Two halves:
	  BUILD   (used from Studio via execute_luau, or at runtime if needed)
	          UIKit.Panel / Button / Text / Card / TabBar / ScrollGrid / Inset / Pill / Sunray /
	          Surface / ListRow / StatRow / AvatarRow / ProgressBar / FancyText / Sticker /
	          HUDTile / BoostIcon / Toast ...
	          UIKit.FinalizeStuds(window)  -- run once the window has an AbsoluteSize
	  SETTERS (used by LocalScripts)
	          UIKit.SetColor / SetEnabled / SetTabSelected / ApplyRarity / SetProgress
	  Motion (hover, pop, spin, confetti, number counters...) lives in UIMotion, not here.

	COLOURS: every Color/Gradient field accepts a "colour spec":
	  "Primary"            theme role (Primary, Danger, Secondary, Tertiary, Info, Premium,
	                       Upgrade, Disabled, Header, Empty) -> resolved through UIKit.Theme.Roles
	  "Green" / "Epic"     palette name (UIKit.Colors) or rarity name
	  "#5BD62A" / Color3   ONE base colour -> auto 3-stop ramp (light top, base, dark bottom)
	  {Base="#5BD62A", Light=0.4, Dark=0.3}   ramp with custom strength
	  {"#a", "#b", "#c"}   explicit stops, evenly spaced
	  {{0,"#a"},{0.35,"#b"},{1,"#c"}}   positioned stops
	  {Flat="#hex"}        no gradient
	  ColorSequence        used as is
	Themes: UIKit.SetTheme("Studs" | "Bright" | customTable) BEFORE building.
	UIKit.RegisterColors{ MyGreen = {...} } adds named gradients.

	Install: ReplicatedStorage.Modules.UIKit (ModuleScript). In edit mode require a CLONE
	so source edits are picked up: local K = require(game.ReplicatedStorage.Modules.UIKit:Clone())

	All sizes are Scale-based. Strokes use StrokeSizingMode.ScaledSize, so thickness is a
	fraction of the element's size and the whole window scales cleanly on any screen.
]]

local UIKit = {}

-- ════════════════════════════════════════════════════════════════════════════
-- TOKENS
-- ════════════════════════════════════════════════════════════════════════════

local FAMILY = "rbxasset://fonts/families/GothamSSm.json"
UIKit.Fonts = {
	Heavy = Font.new(FAMILY, Enum.FontWeight.Heavy), -- titles, buttons, names
	ExtraBold = Font.new(FAMILY, Enum.FontWeight.ExtraBold), -- secondary labels, rarity, inputs
	Bold = Font.new(FAMILY, Enum.FontWeight.Bold), -- body / descriptions
	Medium = Font.new(FAMILY, Enum.FontWeight.Medium),
}

UIKit.Assets = {
	Studs = "rbxassetid://82443028083298", -- stud pattern overlay (on every coloured surface)
	Slash = "rbxassetid://112589768271794", -- glossy diagonal slash in the header, top-left
	Shine = "rbxassetid://118158003530604", -- sparkle burst behind item icons on cards
	Sunray = "rbxassetid://116499879226954", -- rotating rays behind rewards
	SunraySoft = "rbxassetid://138697200333310",
	Trash = "rbxassetid://72452476105638",
	Search = "rbxassetid://78436755454675",
	Chevron = "rbxassetid://95495811511188",
	Placeholder = "rbxassetid://95347905813717", -- template item icon
	StudsAspect = 1.61, -- width / height of the Studs texture (measured), used for its tile size
}

-- Named 3-stop vertical gradients (top -> bottom). Light top, saturated middle, dark bottom.
UIKit.Colors = {
	Green = { "#FFF600", "#3CFF00", "#0FB500" }, -- confirm / buy / equip / claim
	Red = { "#FF7700", "#FF3C00", "#D50000" }, -- close / decline / delete
	Yellow = { "#FFF600", "#FFC300", "#D57200" }, -- secondary action / gold
	Orange = { "#FFE100", "#FFBB00", "#D54000" }, -- tertiary action ("Unequip All")
	Blue = { "#00FFF2", "#00D0FF", "#008ED5" },
	Cyan = { "#00FFE1", "#00D0FF", "#0064D5" },
	Purple = { "#FF00E5", "#BF00FF", "#8700D5" },
	Violet = { "#AB3DFF", "#932DFF", "#6A00FF" },
	Pink = { "#FF00DD", "#FF00A1", "#DD0004" },
	Magenta = { "#FB00FF", "#CC00FF", "#8000D5" },
	Lime = { "#95FF00", "#33FF00", "#1FBD00" },
	Amber = { "#FFCC00", "#FF8000", "#D55900" },
	Rust = { "#FF8800", "#D76400", "#AD4200" },
	Sunset = { "#FFEA00", "#FFA600", "#FF1E00" },
	Ocean = { "#00D9FF", "#0091EB", "#0456D0" },
	Grey = { "#D3D3D3", "#BABABA", "#707070" }, -- disabled / equipped / unselected tab
	Dark = { "#3A3A3A", "#262626", "#141414" },
	BevelHighlight = { "#FFF4B3", "#FFFFFF" }, -- inner highlight stroke gradient

	-- "Bright" set, sampled from glossy simulator-style references (softer, pastel-lit tops).
	BrightGreen = { "#E2FF6E", "#A8F02A", "#62BE12" },
	BrightRed = { "#FF7A95", "#F23D5F", "#C9183F" },
	BrightGold = { "#FFE680", "#FFC93A", "#F29C12" },
	BrightOrange = { "#FFC07A", "#FF9433", "#E0650F" },
	BrightCyan = { "#7DF3FF", "#33D6F7", "#12A9E0" },
	BrightBlue = { "#7CE2FF", "#2EC0F5", "#0E8CD8" },
	BrightPink = { "#FF8AD0", "#FF4DAE", "#E0258A" },
	BrightPurple = { "#D98BFF", "#AE4BFF", "#7E22E6" },
	BrightGrey = { "#E6E6E6", "#C4C4C4", "#8F8F8F" },

	-- Fancy text gradients (titles like "LUCKY BLOCK!", "Mythic Spawned!", "OP").
	TextGold = { "#FFF7A8", "#FFD23A", "#FF9F1A" },
	TextFire = { "#FFE27A", "#FF8A2B", "#FF3B2B" },
	TextPink = { "#FFB3E6", "#FF4DC4", "#D61F9A" },
	TextPurple = { "#E6B3FF", "#B25CFF", "#7A22E6" },
	TextLime = { "#F2FF9E", "#8CFF3A", "#2FD12F" },
	TextCyan = { "#C2FBFF", "#4FE3FF", "#159FE0" },
	-- Robux / cash amounts ("\u{E002} 99", "$1,500"): ExtraBold, black outline 0.10. Approved Nov 2026.
	TextMoney = { "#6FFF00", "#3CFF00", "#0FB500" },

	-- Rainbow: horizontal spectrum (use Rotation 0, or animate with UIMotion.Gradient).
	-- Mark only one thing per screen as rainbow (the special/limited/OP item). Last stop = first
	-- stop so an offset-scrolling gradient loops seamlessly.
	Rainbow = { "#FF3B3B", "#FF9A2B", "#FFE22B", "#4CFF3A", "#2BD9FF", "#4D6BFF", "#C04DFF", "#FF3B3B" },
	TextRainbow = { "#FF6B6B", "#FFB04D", "#FFF04D", "#7CFF5A", "#5AE6FF", "#7A8CFF", "#D57AFF", "#FF6B6B" },
}

-- Rarity ladder. Gradient = card background; Text = gradient for the rarity word.
UIKit.Rarity = {
	Common = { Order = 1, Gradient = { "#F4F4F4", "#C9C9C9", "#8E8E8E" }, Text = { "#FFFFFF", "#DADADA", "#A8A8A8" }, Color = Color3.fromHex("#C9C9C9") },
	Uncommon = { Order = 2, Gradient = { "#B6FF4A", "#3CFF00", "#0FB500" }, Text = { "#6FFF00", "#3CFF00", "#0FB500" }, Color = Color3.fromHex("#3CFF00") },
	Rare = { Order = 3, Gradient = { "#00FFF2", "#00D0FF", "#008ED5" }, Text = { "#00FFF2", "#00D0FF", "#008ED5" }, Color = Color3.fromHex("#00D0FF") },
	Epic = { Order = 4, Gradient = { "#FF00E5", "#BF00FF", "#8700D5" }, Text = { "#FF66F0", "#D04DFF", "#9B2BE0" }, Color = Color3.fromHex("#BF00FF") },
	Legendary = { Order = 5, Gradient = { "#FFF600", "#FFC300", "#D57200" }, Text = { "#FFF600", "#FFC300", "#FF9500" }, Color = Color3.fromHex("#FFC300") },
	Mythic = { Order = 6, Gradient = { "#FF6200", "#FF1E00", "#D40000" }, Text = { "#FF8A3D", "#FF2E2E", "#E00000" }, Color = Color3.fromHex("#FF1E00") },
	Exclusive = { Order = 7, Gradient = { "#FF00DD", "#FF00A1", "#DD0004" }, Text = { "#FF66EB", "#FF2EB5", "#E0004B" }, Color = Color3.fromHex("#FF00A1") },
}

local WHITE = Color3.new(1, 1, 1)
local BLACK = Color3.new(0, 0, 0)
local CENTER = Vector2.new(0.5, 0.5)

-- ════════════════════════════════════════════════════════════════════════════
-- THEMES
-- ════════════════════════════════════════════════════════════════════════════
-- A theme decides: what each ROLE colour is, window/inset surfaces, outline style
-- ("Black" = pure black edges, "Tinted" = dark shade of the surface colour), corner radii
-- (scale of the element's smaller side; nil = square) and whether studs are drawn.
UIKit.Themes = {
	Studs = { -- the TemplateGui look (default)
		Name = "Studs",
		Outline = "Black",
		Roles = {
			Primary = "Green", Danger = "Red", Secondary = "Yellow", Tertiary = "Orange", Info = "Cyan",
			Premium = "Pink", Upgrade = "Violet", Disabled = "Grey", Header = "Rust", Empty = "Dark",
		},
		Body = { Color = BLACK, Transparency = 0.5 },
		Insets = {
			Dark = { Color = BLACK, Transparency = 0.55 },
			Light = { Color = WHITE, Transparency = 0.95 },
			Solid = { Color = Color3.fromRGB(14, 14, 16), Transparency = 0.1 },
		},
		Corners = nil,
		Studs = true,
	},
	Bright = { -- glossy navy look from the reference pack (Item Shop, Stats, Season pass...)
		Name = "Bright",
		Outline = "Tinted",
		Roles = {
			Primary = "BrightGreen", Danger = "BrightRed", Secondary = "BrightGold", Tertiary = "BrightOrange",
			Info = "BrightBlue", Premium = "BrightPink", Upgrade = "BrightPurple", Disabled = "BrightGrey",
			Header = "BrightCyan", Empty = "Dark",
		},
		Body = { Color = Color3.fromHex("#1F2B3A"), Transparency = 0.12 },
		Insets = {
			Dark = { Color = Color3.fromHex("#111923"), Transparency = 0.2 },
			Light = { Color = Color3.fromHex("#2C3B4D"), Transparency = 0.35 },
			Solid = { Color = Color3.fromHex("#172230"), Transparency = 0 },
		},
		Corners = { Panel = 0.025, Box = 0.06, Button = 0.1, Pill = 0.3, Tile = 0.12 },
		Studs = true,
	},
}
UIKit.Theme = UIKit.Themes.Studs

function UIKit.SetTheme(theme)
	if type(theme) == "string" then
		assert(UIKit.Themes[theme], "[UIKit] unknown theme " .. theme)
		theme = UIKit.Themes[theme]
	end
	UIKit.Theme = theme
end

-- Adds / overrides named gradients: UIKit.RegisterColors{ Mint = {"#B8FFE0", "#3DE0A0", "#119966"} }
function UIKit.RegisterColors(map)
	for name, spec in map do
		UIKit.Colors[name] = spec
	end
end

-- ════════════════════════════════════════════════════════════════════════════
-- COLOURS
-- ════════════════════════════════════════════════════════════════════════════

local function toColor(value): Color3
	if typeof(value) == "Color3" then
		return value
	end
	return Color3.fromHex(value)
end

-- One base colour -> 3-stop vertical ramp (lighter top, base middle, deeper bottom).
-- light / dark = 0..1 strength (defaults 0.38 / 0.32).
function UIKit.Ramp(base, light: number?, dark: number?): ColorSequence
	local color = toColor(base)
	local h, s, v = color:ToHSV()
	light = light or 0.38
	dark = dark or 0.32
	local top = Color3.fromHSV(h, s * (1 - light * 0.55), math.min(1, v + (1 - v) * 0.8 + light * 0.12))
	local bottom = Color3.fromHSV(h, math.min(1, s * (1 + dark * 0.3)), v * (1 - dark))
	return ColorSequence.new({
		ColorSequenceKeypoint.new(0, top),
		ColorSequenceKeypoint.new(0.5, color),
		ColorSequenceKeypoint.new(1, bottom),
	})
end

-- Any colour spec (see header) -> ColorSequence.
function UIKit.Sequence(spec, _depth: number?): ColorSequence
	local depth = _depth or 0
	assert(depth < 8, "[UIKit] colour alias loop")
	local kind = typeof(spec)
	if kind == "ColorSequence" then
		return spec
	elseif kind == "Color3" then
		return UIKit.Ramp(spec)
	elseif kind == "string" then
		local roles = UIKit.Theme.Roles
		if roles[spec] then
			return UIKit.Sequence(roles[spec], depth + 1)
		elseif UIKit.Colors[spec] then
			return UIKit.Sequence(UIKit.Colors[spec], depth + 1)
		elseif UIKit.Rarity[spec] then
			return UIKit.Sequence(UIKit.Rarity[spec].Gradient, depth + 1)
		elseif string.sub(spec, 1, 1) == "#" then
			return UIKit.Ramp(spec)
		end
		error("[UIKit] unknown colour '" .. spec .. "'")
	elseif kind == "table" then
		if spec.Flat then
			return ColorSequence.new(toColor(spec.Flat))
		elseif spec.Base then
			return UIKit.Ramp(spec.Base, spec.Light, spec.Dark)
		end
		local points = {}
		for index, stop in spec do
			if type(stop) == "table" then
				table.insert(points, ColorSequenceKeypoint.new(stop[1], toColor(stop[2])))
			else
				table.insert(points, ColorSequenceKeypoint.new(if #spec == 1 then 0 else (index - 1) / (#spec - 1), toColor(stop)))
			end
		end
		if #points == 1 then
			return ColorSequence.new(points[1].Value)
		end
		return ColorSequence.new(points)
	end
	error("[UIKit] bad colour spec: " .. tostring(spec))
end

-- Edge colour for a surface: black, or a deep shade of the surface's darkest stop (Tinted themes).
function UIKit.OutlineColor(spec): Color3
	if UIKit.Theme.Outline ~= "Tinted" or spec == nil then
		return BLACK
	end
	local points = UIKit.Sequence(spec).Keypoints
	local h, s, v = points[#points].Value:ToHSV()
	return Color3.fromHSV(h, math.min(1, s * 1.1), v * 0.42)
end

-- Rounded corner from the theme (kind = "Panel" | "Box" | "Button" | "Pill" | "Tile").
function UIKit.Corner(target: Instance, kind: string): UICorner?
	local corners = UIKit.Theme.Corners
	local radius = corners and corners[kind]
	if not radius then
		return nil
	end
	return UIKit.new("UICorner", { CornerRadius = UDim.new(radius, 0), Parent = target })
end

-- Instance factory. GuiObjects get sane defaults: no border, transparent, centred anchor.
function UIKit.new(className: string, props: { [string]: any }?, children: { Instance }?): any
	local inst = Instance.new(className)
	if inst:IsA("GuiObject") then
		inst.BorderSizePixel = 0
		inst.BackgroundTransparency = 1
		inst.BackgroundColor3 = WHITE
		inst.AnchorPoint = CENTER
		inst.Position = UDim2.fromScale(0.5, 0.5)
		if inst:IsA("GuiButton") then
			inst.AutoButtonColor = false
		end
		if inst:IsA("TextLabel") or inst:IsA("TextButton") or inst:IsA("TextBox") then
			inst.Text = ""
			inst.TextColor3 = WHITE
			inst.FontFace = UIKit.Fonts.Heavy
			inst.TextScaled = true
		end
		if inst:IsA("ImageLabel") or inst:IsA("ImageButton") then
			inst.ScaleType = Enum.ScaleType.Fit
		end
	end
	local parent
	if props then
		for key, value in props do
			if key == "Parent" then
				parent = value
			else
				(inst :: any)[key] = value
			end
		end
	end
	if children then
		for _, child in children do
			child.Parent = inst
		end
	end
	if parent then
		inst.Parent = parent
	end
	return inst
end

-- transparency: optional NumberSequence (e.g. fade edges of a banner).
function UIKit.Gradient(target: Instance, color, rotation: number?, transparency: NumberSequence?): UIGradient
	local gradient = UIKit.new("UIGradient", { Color = UIKit.Sequence(color), Rotation = rotation or 90, Parent = target })
	if transparency then
		gradient.Transparency = transparency
	end
	return gradient
end

-- ScaledSize stroke. position: "Outer" (default) | "Inner" | "Center".
function UIKit.Stroke(target: Instance, thickness: number, color: Color3?, transparency: number?, position: string?, join: Enum.LineJoinMode?): UIStroke
	return UIKit.new("UIStroke", {
		Thickness = thickness,
		Color = color or BLACK,
		Transparency = transparency or 0,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		BorderStrokePosition = Enum.BorderStrokePosition[position or "Outer"],
		LineJoinMode = join or Enum.LineJoinMode.Round,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual,
		Parent = target,
	})
end

-- Signature edge: OUTER outline (black, or tinted in Tinted themes) + white INNER highlight
-- (65% transparent, cream gradient). Text-bearing objects get the strokes on a child
-- "Container" frame so the text is not outlined. color = the surface colour spec (for tinting).
function UIKit.Bevel(target: GuiObject, thickness: number?, join: Enum.LineJoinMode?, color): Instance
	thickness = thickness or 0.08
	local holder: Instance = target
	if target:IsA("TextButton") or target:IsA("TextLabel") or target:IsA("TextBox") then
		holder = UIKit.new("Frame", { Name = "Container", Size = UDim2.fromScale(1, 1), Parent = target })
		local corner = target:FindFirstChildOfClass("UICorner")
		if corner then
			corner:Clone().Parent = holder
		end
	end
	local highlight = UIKit.Stroke(holder, thickness, WHITE, 0.65, "Inner", join)
	highlight.Name = "Highlight"
	UIKit.Gradient(highlight, "BevelHighlight")
	local outline = UIKit.Stroke(holder, thickness, UIKit.OutlineColor(color), 0, "Outer", join)
	outline.Name = "Outline"
	if UIKit.Theme.Outline == "Tinted" then
		target:SetAttribute("TintedOutline", true)
	end
	return holder
end

-- Stud texture overlay. Needs NO clipping: the image is exactly the element's size and draws
-- the texture as one tile (TileSize set by FinalizeStuds), so a rotated element (tilt, shake,
-- wobble, swap) never leaks studs outside its bounds. Roblox ignores ClipsDescendants on
-- rotated UI, which is why the old "huge image inside a clipping BG" leaked when tweened.
-- Rounded corners: the UICorner goes on the image itself.
function UIKit.Studs(target: GuiObject, transparency: number?): Frame?
	if not UIKit.Theme.Studs then
		return nil
	end
	local corner = target:FindFirstChildOfClass("UICorner")
	local bg = UIKit.new("Frame", { Name = "BG", Size = UDim2.fromScale(1, 1), ZIndex = 1, Parent = target })
	local studs = UIKit.new("ImageLabel", {
		Name = "Studs",
		Image = UIKit.Assets.Studs,
		ImageTransparency = transparency or 0,
		ScaleType = Enum.ScaleType.Tile,
		TileSize = UDim2.fromScale(1, 1),
		Size = UDim2.fromScale(1, 1),
		ZIndex = 1,
		Parent = bg,
	})
	if corner then
		corner:Clone().Parent = bg
		corner:Clone().Parent = studs
	end
	return bg
end

-- Pixel size of the stud texture fitted into a window (texture aspect = UIKit.Assets.StudsAspect).
local function StudsTile(windowSize: Vector2): Vector2
	local aspect = UIKit.Assets.StudsAspect
	if windowSize.X / windowSize.Y > aspect then
		return Vector2.new(windowSize.Y * aspect, windowSize.Y)
	end
	return Vector2.new(windowSize.X, windowSize.X / aspect)
end

-- Turns a Studs image (new or legacy "big cropped image") into an element-sized single tile.
function UIKit.TileStuds(image: ImageLabel, tilePixels: Vector2, ownerSize: Vector2)
	image.ScaleType = Enum.ScaleType.Tile
	image.AnchorPoint = Vector2.zero
	image.Position = UDim2.new()
	image.Size = UDim2.fromScale(1, 1)
	image.TileSize = UDim2.fromScale(tilePixels.X / ownerSize.X, tilePixels.Y / ownerSize.Y)
	local holder = image.Parent
	local corner = holder and (holder:FindFirstChildOfClass("UICorner") or (holder.Parent and holder.Parent:FindFirstChildOfClass("UICorner")))
	if corner and not image:FindFirstChildOfClass("UICorner") then
		corner:Clone().Parent = image
	end
end

-- Does this child stick out of its parent (decor bigger than the element: sparkles, rays, slash)?
local function Overflows(child: GuiObject, parent: GuiObject): boolean
	if child:GetAttribute("Spin") or child:GetAttribute("Wobble") then
		return true -- rotating decor always sweeps past the corners
	end
	local size, position = parent.AbsoluteSize, parent.AbsolutePosition
	if size.X > 0 and size.Y > 0 and child.AbsoluteSize.X > 0 then
		local low = child.AbsolutePosition - position
		local high = low + child.AbsoluteSize
		local slack = 1.5
		return low.X < -slack or low.Y < -slack or high.X > size.X + slack or high.Y > size.Y + slack
	end
	-- Not on screen: judge by scale only.
	local s, p, a = child.Size, child.Position, child.AnchorPoint
	local left, top = p.X.Scale - a.X * s.X.Scale, p.Y.Scale - a.Y * s.Y.Scale
	return left < -0.01 or top < -0.01 or left + s.X.Scale > 1.01 or top + s.Y.Scale > 1.01
end

local SURFACE_PROPS = { "Name", "Size", "Position", "AnchorPoint", "Rotation", "ZIndex", "LayoutOrder", "Visible", "BackgroundColor3", "BackgroundTransparency", "BorderSizePixel", "SizeConstraint", "AutomaticSize", "Active", "Interactable", "SelectionOrder" }

local function Recreate(old: GuiObject, className: string): GuiObject
	local new = Instance.new(className)
	for _, property in SURFACE_PROPS do
		pcall(function()
			(new :: any)[property] = (old :: any)[property]
		end)
	end
	for key, value in old:GetAttributes() do
		new:SetAttribute(key, value)
	end
	for _, tag in old:GetTags() do
		new:AddTag(tag)
	end
	for _, child in old:GetChildren() do
		child.Parent = new
	end
	new.Parent = old.Parent
	old:Destroy()
	return new
end

-- Picks the cheapest container that stays correct when the element is rotated:
--   only studs (or nothing that sticks out)  -> plain Frame, no clipping (cheap)
--   decor that sticks out (sparkle, rays...) -> CanvasGroup (the only clip Roblox keeps on rotation)
-- A CanvasGroup used for GroupTransparency / GroupColor3 is left alone. Returns the container.
function UIKit.FitClip(bg: GuiObject): GuiObject
	if bg:IsA("CanvasGroup") and (bg.GroupTransparency > 0 or bg.GroupColor3 ~= WHITE) then
		return bg
	end
	local needsClip = false
	for _, child in bg:GetChildren() do
		if child:IsA("GuiObject") and child.Name ~= "Studs" and child.Name ~= "ShineOverlay" and Overflows(child, bg) then
			needsClip = true
			break
		end
	end
	local className = if needsClip then "CanvasGroup" else "Frame"
	if bg.ClassName ~= className then
		bg = Recreate(bg, className)
	end
	bg.ClipsDescendants = needsClip
	return bg
end

-- Text label in house style: white Heavy text, black scaled outline, TextScaled + max size.
-- spec: Name, Text, Size, Position, AnchorPoint, Weight, Max, Min, Stroke (number|false),
--       StrokeColor, Color, Gradient, AlignX, AlignY, ZIndex, LayoutOrder, RichText, Class,
--       Transparency, Rotation, Parent
function UIKit.Text(spec): TextLabel
	local label = UIKit.new(spec.Class or "TextLabel", {
		Name = spec.Name or "Label",
		Text = spec.Text or "",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		FontFace = UIKit.Fonts[spec.Weight or "Heavy"],
		TextColor3 = spec.Color or WHITE,
		TextTransparency = spec.Transparency or 0,
		TextXAlignment = Enum.TextXAlignment[spec.AlignX or "Center"],
		TextYAlignment = Enum.TextYAlignment[spec.AlignY or "Center"],
		TextWrapped = spec.Wrapped ~= false,
		RichText = spec.RichText == true,
		ZIndex = spec.ZIndex or 2,
		LayoutOrder = spec.LayoutOrder or 0,
		Rotation = spec.Rotation or 0,
	})
	if spec.Stroke ~= false then
		UIKit.Stroke(label, spec.Stroke or 0.1, spec.StrokeColor or BLACK, 0, "Outer")
	end
	UIKit.new("UITextSizeConstraint", { MaxTextSize = spec.Max or 32, MinTextSize = math.min(spec.Min or 1, spec.Max or 32), Parent = label })
	if spec.Gradient then
		UIKit.Gradient(label, spec.Gradient)
	end
	if spec.Parent then
		label.Parent = spec.Parent
	end
	return label
end

-- ════════════════════════════════════════════════════════════════════════════
-- COMPONENTS
-- ════════════════════════════════════════════════════════════════════════════

-- Chunky gradient button.
-- spec: Name, Text, Subtext, Color ("Primary"), Size, Position, AnchorPoint, LayoutOrder, ZIndex,
--       Bevel (0.08), Max (32), TextScale (0.6), Glyph (big single symbol, e.g. "X"),
--       Icon (asset id, shown left of the text), Studs (true), HoverStyle (UIMotion style), Parent
function UIKit.Button(spec): TextButton
	local color = spec.Color or "Primary"
	local button = UIKit.new("TextButton", {
		Name = spec.Name or "Button",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundTransparency = 0,
		LayoutOrder = spec.LayoutOrder or 0,
		ZIndex = spec.ZIndex or 1,
	})
	button:SetAttribute("UIKitButton", true)
	if type(color) == "string" then
		button:SetAttribute("UIKitColor", color)
	end
	if spec.HoverStyle then
		button:SetAttribute("HoverStyle", spec.HoverStyle)
	end
	UIKit.Corner(button, "Button")
	UIKit.Gradient(button, color)
	UIKit.Bevel(button, spec.Bevel or 0.08, nil, color)
	if spec.Studs ~= false then
		UIKit.Studs(button)
	end

	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(0.7, 0.7), SizeConstraint = Enum.SizeConstraint.RelativeYY, Position = UDim2.fromScale(0.06, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 2, Parent = button })
		UIKit.Text({ Name = "Title", Text = spec.Text or "", AlignX = "Left", Size = UDim2.fromScale(0.62, spec.TextScale or 0.6), Position = UDim2.fromScale(0.34, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = spec.Max or 32, Stroke = 0.11, Parent = button })
	elseif spec.Glyph then
		UIKit.Text({ Name = "Icon", Text = spec.Glyph, Size = UDim2.fromScale(1, 0.55), Max = spec.Max or 48, Stroke = 0.08, Parent = button })
	elseif spec.Subtext then
		UIKit.Text({ Name = "Title", Text = spec.Text or "", Size = UDim2.fromScale(0.9, 0.46), Position = UDim2.fromScale(0.5, 0.36), Max = spec.Max or 32, Stroke = 0.11, Parent = button })
		UIKit.Text({ Name = "Subtext", Text = spec.Subtext, Size = UDim2.fromScale(0.9, 0.32), Position = UDim2.fromScale(0.5, 0.75), Weight = "ExtraBold", Max = math.floor((spec.Max or 32) * 0.75), Stroke = 0.12, Parent = button })
	else
		UIKit.Text({ Name = "Title", Text = spec.Text or "", Size = UDim2.fromScale(0.9, spec.TextScale or 0.6), Max = spec.Max or 32, Stroke = 0.11, Parent = button })
	end

	if spec.Parent then
		button.Parent = spec.Parent
	end
	return button
end

-- Dark (recessed) or Light (subtle raised) container box.
-- spec: Name, Size, Position, AnchorPoint, Style ("Dark" | "Light" | "Solid"), Stroke, LayoutOrder, Parent
function UIKit.Inset(spec): Frame
	local style = spec.Style or "Dark"
	local frame = UIKit.new("Frame", {
		Name = spec.Name or "Inset",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		LayoutOrder = spec.LayoutOrder or 0,
	})
	local thickness = spec.Stroke or 0.03
	local surface = UIKit.Theme.Insets[style] or UIKit.Theme.Insets.Dark
	frame.BackgroundColor3 = surface.Color
	frame.BackgroundTransparency = surface.Transparency
	local join = if UIKit.Theme.Corners then Enum.LineJoinMode.Round else Enum.LineJoinMode.Miter
	UIKit.Corner(frame, "Box")
	if style == "Light" then
		UIKit.Stroke(frame, thickness, WHITE, 0.9, "Inner", join)
	else
		UIKit.Stroke(frame, thickness, WHITE, if style == "Solid" then 0.88 else 0.9, "Inner", join)
		UIKit.Stroke(frame, thickness, BLACK, 0, "Outer", join)
	end
	if spec.Parent then
		frame.Parent = spec.Parent
	end
	return frame
end

-- Small coloured tag ("NEW!", "x3", "EQUIPPED", "Upgrade II").
-- spec: Name, Text, Color, Size, Position, AnchorPoint, Rotation, ZIndex, Max, Parent
function UIKit.Pill(spec): Frame
	local pill = UIKit.new("Frame", {
		Name = spec.Name or "Pill",
		Size = spec.Size or UDim2.fromScale(0.4, 0.15),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundTransparency = 0,
		Rotation = spec.Rotation or 0,
		ZIndex = spec.ZIndex or 4,
		LayoutOrder = spec.LayoutOrder or 0,
	})
	UIKit.Corner(pill, "Pill")
	UIKit.Gradient(pill, spec.Color or "Primary")
	UIKit.Bevel(pill, spec.Bevel or 0.07, nil, spec.Color or "Primary")
	UIKit.Text({ Name = "Title", Text = spec.Text or "", Size = UDim2.fromScale(0.92, 0.72), Max = spec.Max or 20, Stroke = 0.12, ZIndex = (spec.ZIndex or 4) + 1, Parent = pill })
	if spec.Parent then
		pill.Parent = spec.Parent
	end
	return pill
end

-- Notification badge: tilted yellow circle with a big "!" (WarningLabel on HUD buttons).
-- Give it attribute Wobble for UIMotion idle life, or pulse it in the controller.
-- spec: Name ("WarningLabel"), Text ("!"), Color ("Red"), Size (0.45), Position (0.8, 0.24), Rotation (12), ZIndex, Parent
function UIKit.Badge(spec)
	local parent = spec.Parent
	local badge = UIKit.new("TextLabel", {
		Name = spec.Name or "WarningLabel",
		Size = spec.Size or UDim2.fromScale(0.45, 0.45),
		Position = spec.Position or UDim2.fromScale(0.8, 0.24),
		BackgroundTransparency = 0,
		TextTransparency = 1,
		Rotation = spec.Rotation or 12,
		ZIndex = spec.ZIndex or ((parent and parent:IsA("GuiObject") and parent.ZIndex or 1) + 5),
	})
	UIKit.Gradient(badge, spec.Color or "Red")
	-- Border mode: on a TextLabel a Contextual stroke would outline the (hidden) text instead
	UIKit.Stroke(badge, 0.06, BLACK, 0, "Outer").ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	UIKit.new("UICorner", { CornerRadius = UDim.new(1, 0), Parent = badge })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = badge })
	UIKit.Text({ Name = "Mark", Text = spec.Text or "!", Size = UDim2.fromScale(0.8, 0.8), Max = 60, Stroke = 0.12, ZIndex = badge.ZIndex + 1, Parent = badge })
	if parent then
		badge.Parent = parent
	end
	return badge
end

-- Window shell: translucent body, coloured studded header with (icon +) title + close button.
-- spec: Name, Title, Color (header colour spec, default role "Header"), Icon (asset id) or
--       IconGlyph (emoji), Size, Aspect (W/H), HeaderHeight (fraction of H), Closable (true),
--       Visible (false), Margin, Parent
-- returns { Frame, Header, Title, Icon, Close, Body }
function UIKit.Panel(spec)
	local aspect = spec.Aspect or 1.61
	local headerHeight = spec.HeaderHeight or 0.138
	local headerColor = spec.Color or "Header"
	local bodyStyle = UIKit.Theme.Body
	local panel = UIKit.new("Frame", {
		Name = spec.Name or "Panel",
		Size = spec.Size or UDim2.fromScale(0.5375, 0.593),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		BackgroundColor3 = bodyStyle.Color,
		BackgroundTransparency = bodyStyle.Transparency,
		Visible = spec.Visible == true,
		ZIndex = spec.ZIndex or 1,
	})
	panel:SetAttribute("UIWindow", spec.Name or "Panel")
	UIKit.Corner(panel, "Panel")
	UIKit.Stroke(panel, 0.007, WHITE, 0.75, "Inner")
	UIKit.Stroke(panel, 0.008, UIKit.OutlineColor(headerColor), 0, "Outer")
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = aspect, Parent = panel })

	local header = UIKit.new("Frame", {
		Name = "Header",
		Size = UDim2.fromScale(1, headerHeight),
		Position = UDim2.fromScale(0.5, 0),
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundTransparency = 0,
		ZIndex = 2,
		Parent = panel,
	})
	UIKit.Gradient(header, headerColor)
	UIKit.Bevel(header, 0.055, nil, headerColor)
	local headerBG = UIKit.Studs(header)
	-- Glossy slash in the top-left corner (sized in header heights, so it works at any aspect).
	local headerAspect = aspect / headerHeight
	if headerBG and spec.Slash ~= false then
		UIKit.new("ImageLabel", {
			Name = "Slash",
			Image = UIKit.Assets.Slash,
			Size = UDim2.fromScale(1.76 / headerAspect, 2.73),
			Position = UDim2.fromScale(0.874 / headerAspect, 0.602),
			ZIndex = 2,
			Parent = headerBG,
		})
	end

	-- Optional icon left of the title (slightly bigger than the bar, like the reference headers).
	local icon
	local titleX = 0.019
	if spec.Icon or spec.IconGlyph then
		local iconSize = 1.15 / headerAspect
		if spec.Icon then
			icon = UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(iconSize, 1.15), Position = UDim2.fromScale(0.015, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 4, Parent = header })
		else
			icon = UIKit.Text({ Name = "Icon", Text = spec.IconGlyph, Size = UDim2.fromScale(iconSize, 0.9), Position = UDim2.fromScale(0.015, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = 100, Stroke = 0.05, ZIndex = 4, Parent = header })
		end
		titleX = 0.015 + iconSize + 0.012
	end

	local title = UIKit.Text({
		Name = "Title",
		Text = spec.Title or "Title",
		Size = UDim2.fromScale(0.75 - titleX, 0.545),
		Position = UDim2.fromScale(titleX, 0.5),
		AnchorPoint = Vector2.new(0, 0.5),
		AlignX = "Left",
		Max = 48,
		Stroke = 0.08,
		ZIndex = 3,
		Parent = header,
	})

	local close
	if spec.Closable ~= false then
		close = UIKit.Button({
			Name = "CloseBtn",
			Color = "Danger",
			HoverStyle = "Bounce,Tilt",
			Glyph = "X",
			Bevel = 0.05,
			Size = UDim2.fromScale(1 / headerAspect, 1),
			Position = UDim2.fromScale(1, 0.5),
			AnchorPoint = Vector2.new(1, 0.5),
			ZIndex = 3,
			Parent = header,
		})
	end

	local body = UIKit.new("Frame", {
		Name = "Body",
		Size = UDim2.fromScale(1, 1 - headerHeight),
		Position = UDim2.fromScale(0.5, 1),
		AnchorPoint = Vector2.new(0.5, 1),
		Parent = panel,
	})
	-- Equal visual margin on all sides: 2.2% of width horizontally, converted for height.
	local margin = spec.Margin or 0.022
	UIKit.new("UIPadding", {
		PaddingLeft = UDim.new(margin, 0),
		PaddingRight = UDim.new(margin, 0),
		PaddingTop = UDim.new(margin * aspect / (1 - headerHeight), 0),
		PaddingBottom = UDim.new(margin * aspect / (1 - headerHeight), 0),
		Parent = body,
	})

	if spec.Parent then
		panel.Parent = spec.Parent
	end
	return { Frame = panel, Header = header, Title = title, Icon = icon, Close = close, Body = body }
end

-- Item card: rarity-coloured studded tile with icon, rarity word and name.
-- spec: Name ("Template"), Rarity, Title, Image, Size, LayoutOrder, Parent
-- Children (for runtime): Tile, Tile.Icon (ImageLabel), Tile.Glyph (TextLabel, hidden),
--   Tile.Viewport (ViewportFrame, hidden), RarityLabel, NameLabel, Lock (hidden),
--   EquippedPill (hidden), LevelPill (hidden), Select (hidden selection outline)
function UIKit.Card(spec): Frame
	local rarity = spec.Rarity or "Common"
	local card = UIKit.new("Frame", {
		Name = spec.Name or "Template",
		Size = spec.Size or UDim2.fromScale(1, 1),
		LayoutOrder = spec.LayoutOrder or 0,
	})
	card:SetAttribute("Rarity", rarity)

	local tile = UIKit.new("Frame", { Name = "Tile", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 0, Parent = card })
	UIKit.Corner(tile, "Tile")
	UIKit.Gradient(tile, UIKit.Rarity[rarity].Gradient)
	local join = if UIKit.Theme.Corners then Enum.LineJoinMode.Round else Enum.LineJoinMode.Miter
	UIKit.Stroke(tile, 0.025, WHITE, 0.5, "Inner", join).Name = "Highlight"
	UIKit.Stroke(tile, 0.025, UIKit.OutlineColor(UIKit.Rarity[rarity].Gradient), 0, "Outer", join).Name = "Outline"
	local bg = UIKit.Studs(tile)
	if bg then
		UIKit.new("ImageLabel", { Name = "Shine", Image = UIKit.Assets.Shine, ImageTransparency = 0.1, Size = UDim2.fromScale(1.6, 1.6), ZIndex = 1, Parent = bg })
	end

	UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Image or UIKit.Assets.Placeholder, Size = UDim2.fromScale(0.68, 0.68), Position = UDim2.fromScale(0.5, 0.42), ZIndex = 2, Parent = tile })
	UIKit.Text({ Name = "Glyph", Text = "", Size = UDim2.fromScale(0.6, 0.5), Position = UDim2.fromScale(0.5, 0.42), Max = 100, Stroke = 0.04, ZIndex = 2, Parent = tile }).Visible = false
	UIKit.new("ViewportFrame", { Name = "Viewport", Size = UDim2.fromScale(0.86, 0.72), Position = UDim2.fromScale(0.5, 0.41), BackgroundTransparency = 1, Ambient = Color3.fromRGB(200, 200, 200), LightColor = WHITE, LightDirection = Vector3.new(-1, -1.5, -1), ZIndex = 2, Visible = false, Parent = tile })

	UIKit.Text({ Name = "RarityLabel", Text = rarity, Weight = "ExtraBold", Size = UDim2.fromScale(0.92, 0.13), Position = UDim2.fromScale(0.5, 0.775), Max = 22, Stroke = 0.12, Gradient = UIKit.Rarity[rarity].Text, ZIndex = 3, Parent = tile })
	UIKit.Text({ Name = "NameLabel", Text = spec.Title or "Item Name", Size = UDim2.fromScale(0.92, 0.15), Position = UDim2.fromScale(0.5, 0.9), Max = 26, Stroke = 0.12, ZIndex = 3, Parent = tile })

	-- Locked state: dark veil + "?" — item still readable as a silhouette.
	local lock = UIKit.new("Frame", { Name = "Lock", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLACK, BackgroundTransparency = 0.35, ZIndex = 5, Visible = false, Parent = tile })
	UIKit.Text({ Name = "Mark", Text = "?", Size = UDim2.fromScale(0.5, 0.36), Position = UDim2.fromScale(0.5, 0.42), Max = 80, Stroke = 0.06, Color = Color3.fromRGB(200, 200, 200), ZIndex = 6, Parent = lock })

	UIKit.Pill({ Name = "EquippedPill", Text = "EQUIPPED", Color = "Primary", Size = UDim2.fromScale(0.78, 0.15), Position = UDim2.fromScale(0.5, 0.02), AnchorPoint = Vector2.new(0.5, 0), ZIndex = 7, Parent = card }).Visible = false
	UIKit.Pill({ Name = "LevelPill", Text = "BASE", Color = "Upgrade", Size = UDim2.fromScale(0.5, 0.14), Position = UDim2.fromScale(0.04, 0.04), AnchorPoint = Vector2.new(0, 0), ZIndex = 7, Parent = card }).Visible = false

	local select = UIKit.new("Frame", { Name = "Select", Size = UDim2.fromScale(1, 1), ZIndex = 8, Visible = false, Parent = card })
	UIKit.Stroke(select, 0.045, WHITE, 0, "Outer", Enum.LineJoinMode.Miter)

	if spec.Parent then
		card.Parent = spec.Parent
	end
	return card
end

-- Scrolling grid of square-ish cells. Cells keep their aspect on every screen.
-- spec: Name, Size, Position, AnchorPoint, Columns (5), CellAspect (1), Gap (0.02), Parent
function UIKit.ScrollGrid(spec): ScrollingFrame
	local columns = spec.Columns or 5
	local gap = spec.Gap or 0.02
	local scroll = UIKit.new("ScrollingFrame", {
		Name = spec.Name or "Grid",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		ScrollBarThickness = 5,
		ScrollBarImageColor3 = WHITE,
		ScrollBarImageTransparency = 0.4,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		CanvasSize = UDim2.new(),
		ClipsDescendants = true,
		Selectable = false,
	})
	local side = 0.012 -- keeps outer strokes from being clipped
	local cell = (1 - side * 2 - gap * (columns - 1) - 0.02) / columns
	local grid = UIKit.new("UIGridLayout", {
		CellSize = UDim2.fromScale(cell, 1),
		CellPadding = UDim2.new(gap, 0, 0, 8),
		SortOrder = Enum.SortOrder.LayoutOrder,
		HorizontalAlignment = Enum.HorizontalAlignment.Left,
		Parent = scroll,
	})
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = spec.CellAspect or 1, Parent = grid })
	UIKit.new("UIPadding", {
		PaddingLeft = UDim.new(side, 0),
		PaddingRight = UDim.new(side, 0),
		PaddingTop = UDim.new(0, 6),
		PaddingBottom = UDim.new(0, 8),
		Parent = scroll,
	})
	if spec.Parent then
		scroll.Parent = spec.Parent
	end
	return scroll
end

-- Row of tab buttons in a light inset bar. Tabs: { {Name, Text, Color}, ... }
function UIKit.TabBar(spec): Frame
	local bar = UIKit.Inset({ Name = spec.Name or "TabBar", Style = "Light", Size = spec.Size, Position = spec.Position, AnchorPoint = spec.AnchorPoint, Parent = spec.Parent })
	UIKit.new("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal,
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0.015, 0),
		SortOrder = Enum.SortOrder.LayoutOrder,
		Parent = bar,
	})
	local count = #spec.Tabs
	local width = (0.97 - 0.015 * (count - 1)) / count
	for index, tab in spec.Tabs do
		local button = UIKit.Button({ Name = tab.Name, Text = tab.Text, Color = tab.Color or "Secondary", Size = UDim2.fromScale(width, 0.78), LayoutOrder = index, Parent = bar })
		button:SetAttribute("TabColor", tab.Color or "Secondary")
	end
	return bar
end

-- Light rays behind a reward. Attribute Spin (deg/s) = UIMotion spins it while it is on screen.
-- spec: Name, Image, Color (Color3), Transparency, Size, Position, ZIndex, Spin (20; 0 = static), Parent
function UIKit.Sunray(spec): ImageLabel
	local ray = UIKit.new("ImageLabel", {
		Name = spec.Name or "Sunray",
		Image = spec.Image or UIKit.Assets.Sunray,
		ImageColor3 = spec.Color or WHITE,
		ImageTransparency = spec.Transparency or 0.2,
		Size = spec.Size or UDim2.fromScale(1.4, 1.4),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		ZIndex = spec.ZIndex or 1,
	})
	ray:SetAttribute("Spin", spec.Spin or 20)
	if spec.Parent then
		ray.Parent = spec.Parent
	end
	return ray
end

-- Full-screen dim layer for modals. Active = true swallows clicks behind it.
function UIKit.Dimmer(parent: Instance, transparency: number?): Frame
	return UIKit.new("Frame", {
		Name = "Dimmer",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = BLACK,
		BackgroundTransparency = transparency or 0.35,
		Active = true,
		ZIndex = 0,
		Parent = parent,
	})
end

-- ════════════════════════════════════════════════════════════════════════════
-- BUILD-TIME FINALISATION (Studio)
-- ════════════════════════════════════════════════════════════════════════════

-- Makes stud density identical across a whole window: every Studs image becomes an element-sized
-- tile whose TileSize = the texture fitted to the WINDOW (the template convention), and every BG
-- container gets the cheapest rotation-safe class (UIKit.FitClip). Also upgrades legacy studs
-- (big cropped image in a clipping BG). Needs AbsoluteSize, so the window must be visible inside
-- an enabled ScreenGui (see UIKit.WithVisible). Returns the number of stud images.
function UIKit.FinalizeStuds(window: GuiObject): number
	local windowSize = window.AbsoluteSize
	if windowSize.X < 1 or windowSize.Y < 1 then
		warn("[UIKit] FinalizeStuds: window has no AbsoluteSize (make it visible first)")
		return 0
	end
	local tile = StudsTile(windowSize)
	local count = 0
	local containers = {}
	for _, item in window:GetDescendants() do
		if item:IsA("ImageLabel") and item.Name == "Studs" then
			local holder = item.Parent
			local owner = holder and holder.Parent
			if owner and owner:IsA("GuiObject") then
				local size = owner.AbsoluteSize
				if size.X > 0 and size.Y > 0 then
					UIKit.TileStuds(item, tile, size)
					count += 1
				end
			end
		elseif item.Name == "BG" and (item.ClassName == "Frame" or item.ClassName == "CanvasGroup") then
			table.insert(containers, item)
		end
	end
	for _, bg in containers do
		UIKit.FitClip(bg)
	end
	return count
end

-- Temporarily shows `window` (and enables its ScreenGui / ancestors), runs fn, restores.
function UIKit.WithVisible(window: GuiObject, fn: () -> ())
	local restore = {}
	local node: Instance? = window
	while node and node ~= game do
		if node:IsA("GuiObject") then
			restore[node] = { "Visible", node.Visible }
			node.Visible = true
		elseif node:IsA("LayerCollector") then
			restore[node] = { "Enabled", (node :: any).Enabled }
			;(node :: any).Enabled = true
		end
		node = node.Parent
	end
	task.wait()
	local ok, err = pcall(fn)
	for inst, pair in restore do
		(inst :: any)[pair[1]] = pair[2]
	end
	if not ok then
		error(err, 0)
	end
end

-- ════════════════════════════════════════════════════════════════════════════
-- MORE COMPONENTS (reference pack: shop rows, stats, banners, progress, HUD tiles...)
-- ════════════════════════════════════════════════════════════════════════════

local MUTED = Color3.fromRGB(205, 212, 222)

-- Coloured box: promo banner, gamepass card, coloured strip inside a window.
-- spec: Name, Color ("Secondary"), Size, Position, AnchorPoint, Rotation (gradient, 90),
--       Bevel (0.03), Studs (true), LayoutOrder, ZIndex, Parent
function UIKit.Surface(spec): Frame
	local color = spec.Color or "Secondary"
	local frame = UIKit.new("Frame", {
		Name = spec.Name or "Surface",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundTransparency = 0,
		LayoutOrder = spec.LayoutOrder or 0,
		ZIndex = spec.ZIndex or 1,
	})
	UIKit.Corner(frame, "Box")
	UIKit.Gradient(frame, color, spec.Rotation)
	UIKit.Bevel(frame, spec.Bevel or 0.03, nil, color)
	if spec.Studs ~= false then
		UIKit.Studs(frame)
	end
	if spec.Parent then
		frame.Parent = spec.Parent
	end
	return frame
end

-- Big outlined title with gradient fill ("LUCKY BLOCK!", "Mythic Spawned!", timers, prices).
-- spec: as UIKit.Text, plus Gradient ("TextGold"); StrokeColor defaults to a dark shade of it.
function UIKit.FancyText(spec): TextLabel
	local copy = table.clone(spec)
	copy.Gradient = spec.Gradient or "TextGold"
	copy.Stroke = spec.Stroke or 0.14
	copy.Max = spec.Max or 64
	if copy.StrokeColor == nil then
		local points = UIKit.Sequence(copy.Gradient).Keypoints
		local h, s, v = points[#points].Value:ToHSV()
		copy.StrokeColor = Color3.fromHSV(h, math.min(1, s * 1.1), v * 0.3)
	end
	return UIKit.Text(copy)
end

-- Tilted promo sticker ("OP", "OP DEAL", "67% Off, Buy Now!").
function UIKit.Sticker(spec): TextLabel
	local copy = table.clone(spec)
	copy.Name = spec.Name or "Sticker"
	copy.Gradient = spec.Gradient or "TextPink"
	copy.Rotation = spec.Rotation or -12
	copy.ZIndex = spec.ZIndex or 6
	copy.Max = spec.Max or 40
	return UIKit.FancyText(copy)
end

-- Square dark well with slow rays behind an icon (shop rows, rewards).
local function IconWell(parent: Instance, spec, size: UDim2, position: UDim2, anchor: Vector2)
	local well = UIKit.Inset({ Name = "IconWell", Style = "Dark", Stroke = 0.03, Size = size, Position = position, AnchorPoint = anchor, Parent = parent })
	well.ClipsDescendants = true
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = well })
	if spec.Rays ~= false then
		UIKit.Sunray({ Color = spec.RayColor or WHITE, Transparency = 0.6, Size = UDim2.fromScale(1.5, 1.5), Spin = 12, Parent = well })
	end
	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(0.78, 0.78), ZIndex = 3, Parent = well })
	else
		UIKit.Text({ Name = "Icon", Text = spec.Glyph or "?", Size = UDim2.fromScale(0.75, 0.75), Max = 100, Stroke = 0.04, ZIndex = 3, Parent = well })
	end
	return well
end

-- Shop / offer row: icon well, title + description, stacked buttons on the right.
-- spec: Name, Title, Description, Icon | Glyph, RayColor, Rays (true),
--       Buttons = { {Name, Text, Subtext, Color, Icon}, ... }, Aspect (row W/H, 4.4),
--       ButtonsWidth (0.26), Style ("Solid"), Size, LayoutOrder, Parent
function UIKit.ListRow(spec): Frame
	local aspect = spec.Aspect or 4.4
	local row = UIKit.Inset({ Name = spec.Name or "Row", Style = spec.Style or "Solid", Stroke = 0.02, Size = spec.Size or UDim2.fromScale(1, 1), LayoutOrder = spec.LayoutOrder })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = aspect, Parent = row })
	local wellHeight = 0.8
	IconWell(row, spec, UDim2.fromScale(wellHeight / aspect, wellHeight), UDim2.fromScale(0.025, 0.5), Vector2.new(0, 0.5))

	local buttons = spec.Buttons or {}
	local infoX = 0.025 + wellHeight / aspect + 0.025
	local buttonsWidth = if #buttons > 0 then (spec.ButtonsWidth or 0.26) else 0
	local infoWidth = 1 - infoX - buttonsWidth - 0.05
	UIKit.Text({ Name = "Title", Text = spec.Title or "Title", AlignX = "Left", Size = UDim2.fromScale(infoWidth, 0.28), Position = UDim2.fromScale(infoX, 0.1), AnchorPoint = Vector2.zero, Max = 36, Stroke = 0.1, Parent = row })
	UIKit.Text({ Name = "Description", Text = spec.Description or "", Weight = "Bold", Color = MUTED, AlignX = "Left", AlignY = "Top", Size = UDim2.fromScale(infoWidth, 0.48), Position = UDim2.fromScale(infoX, 0.42), AnchorPoint = Vector2.zero, Max = 20, Stroke = 0.12, Parent = row })

	if #buttons > 0 then
		local column = UIKit.new("Frame", { Name = "Buttons", Size = UDim2.fromScale(buttonsWidth, 0.82), Position = UDim2.fromScale(0.975, 0.5), AnchorPoint = Vector2.new(1, 0.5), Parent = row })
		UIKit.new("UIListLayout", { Padding = UDim.new(0.08, 0), VerticalAlignment = Enum.VerticalAlignment.Center, HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Parent = column })
		for index, buttonSpec in buttons do
			local copy = table.clone(buttonSpec)
			copy.Size = UDim2.fromScale(1, (1 - 0.08 * (#buttons - 1)) / #buttons)
			copy.LayoutOrder = index
			copy.Parent = column
			UIKit.Button(copy)
		end
	end
	if spec.Parent then
		row.Parent = spec.Parent
	end
	return row
end

-- Label / value row (stats screen, leaderboard line).
-- spec: Name, Icon | Glyph, Label, Value, Aspect (6), Style ("Solid"), Size, LayoutOrder, Parent
function UIKit.StatRow(spec): Frame
	local aspect = spec.Aspect or 6
	local row = UIKit.Inset({ Name = spec.Name or "StatRow", Style = spec.Style or "Solid", Stroke = 0.03, Size = spec.Size or UDim2.fromScale(1, 1), LayoutOrder = spec.LayoutOrder })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = aspect, Parent = row })
	local iconWidth = 0.72 / aspect
	local hasIcon = spec.Icon ~= nil or spec.Glyph ~= nil
	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(iconWidth, 0.72), Position = UDim2.fromScale(0.03, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 2, Parent = row })
	elseif spec.Glyph then
		UIKit.Text({ Name = "Icon", Text = spec.Glyph, Size = UDim2.fromScale(iconWidth, 0.72), Position = UDim2.fromScale(0.03, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = 100, Stroke = 0.04, Parent = row })
	end
	local x = if hasIcon then 0.03 + iconWidth + 0.025 else 0.04
	UIKit.Text({ Name = "Label", Text = spec.Label or "Label:", AlignX = "Left", Size = UDim2.fromScale(0.62 - x, 0.5), Position = UDim2.fromScale(x, 0.5), AnchorPoint = Vector2.new(0, 0.5), Max = 36, Parent = row })
	UIKit.Text({ Name = "Value", Text = spec.Value or "0", AlignX = "Right", Size = UDim2.fromScale(0.34, 0.5), Position = UDim2.fromScale(0.965, 0.5), AnchorPoint = Vector2.new(1, 0.5), Max = 36, Parent = row })
	if spec.Parent then
		row.Parent = spec.Parent
	end
	return row
end

-- Player row (gift / invite / trade lists).
-- spec: Name, DisplayName, Username, Image, Button ({Text, Color} or false), Aspect (5.2), Size,
--       LayoutOrder, Parent
function UIKit.AvatarRow(spec): Frame
	local aspect = spec.Aspect or 5.2
	local row = UIKit.Inset({ Name = spec.Name or "PlayerRow", Style = "Solid", Stroke = 0.025, Size = spec.Size or UDim2.fromScale(1, 1), LayoutOrder = spec.LayoutOrder })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = aspect, Parent = row })
	local avatar = UIKit.new("ImageLabel", { Name = "Avatar", Image = spec.Image or "", BackgroundTransparency = 0, BackgroundColor3 = Color3.fromRGB(235, 235, 235), Size = UDim2.fromScale(0.72 / aspect, 0.72), Position = UDim2.fromScale(0.03, 0.5), AnchorPoint = Vector2.new(0, 0.5), ZIndex = 2, Parent = row })
	UIKit.Corner(avatar, "Box")
	UIKit.Stroke(avatar, 0.04, BLACK, 0, "Outer")
	local x = 0.03 + 0.72 / aspect + 0.025
	UIKit.Text({ Name = "DisplayName", Text = spec.DisplayName or "Player", AlignX = "Left", Size = UDim2.fromScale(0.45, 0.36), Position = UDim2.fromScale(x, 0.4), AnchorPoint = Vector2.new(0, 0.5), Max = 32, Parent = row })
	UIKit.Text({ Name = "Username", Text = "@" .. (spec.Username or "player"), Weight = "Bold", Color = MUTED, AlignX = "Left", Size = UDim2.fromScale(0.45, 0.2), Position = UDim2.fromScale(x, 0.72), AnchorPoint = Vector2.new(0, 0.5), Max = 18, Stroke = 0.12, Parent = row })
	if spec.Button ~= false then
		local buttonSpec = spec.Button or {}
		UIKit.Button({ Name = buttonSpec.Name or "ActionBtn", Text = buttonSpec.Text or "Gift", Color = buttonSpec.Color or "Info", Size = UDim2.fromScale(0.27, 0.6), Position = UDim2.fromScale(0.97, 0.5), AnchorPoint = Vector2.new(1, 0.5), Parent = row })
	end
	if spec.Parent then
		row.Parent = spec.Parent
	end
	return row
end

-- Progress bar: dark track, gradient fill, centred label, optional round badge on the left.
-- spec: Name, Fill (0..1), Color ("Primary"), Text, Icon (badge image), TrackColor, Bevel (0.08),
--       Size, Position, AnchorPoint, LayoutOrder, ZIndex, Max, Parent
-- Children: Fill, Label, Badge. Update with UIKit.SetProgress (or UIMotion.Numbers.Progress).
function UIKit.ProgressBar(spec): Frame
	local color = spec.Color or "Primary"
	local track = UIKit.new("Frame", {
		Name = spec.Name or "Progress",
		Size = spec.Size or UDim2.fromScale(1, 0.1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundColor3 = spec.TrackColor or Color3.fromRGB(22, 28, 36),
		BackgroundTransparency = 0.1,
		LayoutOrder = spec.LayoutOrder or 0,
		ZIndex = spec.ZIndex or 1,
	})
	UIKit.Corner(track, "Pill")
	UIKit.Stroke(track, spec.Bevel or 0.08, UIKit.OutlineColor(color), 0, "Outer").Name = "Outline"
	local fill = UIKit.new("Frame", { Name = "Fill", Size = UDim2.fromScale(math.clamp(spec.Fill or 0.5, 0, 1), 1), Position = UDim2.fromScale(0, 0.5), AnchorPoint = Vector2.new(0, 0.5), BackgroundTransparency = 0, ZIndex = 2, Parent = track })
	UIKit.Corner(fill, "Pill")
	UIKit.Gradient(fill, color)
	UIKit.Stroke(fill, spec.Bevel or 0.08, WHITE, 0.65, "Inner").Name = "Highlight"
	UIKit.Text({ Name = "Label", Text = spec.Text or "", Size = UDim2.fromScale(0.94, 0.62), Max = spec.Max or 24, ZIndex = 3, Parent = track })
	if spec.Icon then
		local badge = UIKit.new("ImageLabel", { Name = "Badge", Image = spec.Icon, BackgroundTransparency = 0, BackgroundColor3 = Color3.fromRGB(240, 240, 240), Size = UDim2.fromScale(1.35, 1.35), SizeConstraint = Enum.SizeConstraint.RelativeYY, Position = UDim2.fromScale(0, 0.5), ZIndex = 4, Parent = track })
		UIKit.new("UICorner", { CornerRadius = UDim.new(0.5, 0), Parent = badge })
		UIKit.Stroke(badge, 0.06, UIKit.OutlineColor(color), 0, "Outer")
	end
	if spec.Parent then
		track.Parent = spec.Parent
	end
	return track
end

-- Square HUD menu tile (Store / Quests / Config): coloured tile, icon, caps label.
-- spec: Name, Text, Icon | Glyph, Color ("Info"), HoverStyle ("Bounce,IconWiggle"), Size, LayoutOrder, Parent
function UIKit.HUDTile(spec): TextButton
	local color = spec.Color or "Info"
	local tile = UIKit.new("TextButton", {
		Name = spec.Name or "Tile",
		Size = spec.Size or UDim2.fromScale(1, 1),
		Position = spec.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = spec.AnchorPoint or CENTER,
		BackgroundTransparency = 0,
		LayoutOrder = spec.LayoutOrder or 0,
	})
	tile:SetAttribute("UIKitButton", true)
	tile:SetAttribute("HoverStyle", spec.HoverStyle or "Bounce,IconWiggle")
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = tile })
	UIKit.Corner(tile, "Tile")
	UIKit.Gradient(tile, color)
	UIKit.Bevel(tile, 0.05, nil, color)
	UIKit.Studs(tile, 0.3)
	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(0.74, 0.74), Position = UDim2.fromScale(0.5, 0.44), ZIndex = 3, Parent = tile })
	else
		UIKit.Text({ Name = "Icon", Text = spec.Glyph or "?", Size = UDim2.fromScale(0.62, 0.55), Position = UDim2.fromScale(0.5, 0.42), Max = 100, Stroke = 0.04, ZIndex = 3, Parent = tile })
	end
	UIKit.Text({ Name = "Title", Text = spec.Text or "", Size = UDim2.fromScale(1.05, 0.26), Position = UDim2.fromScale(0.5, 0.86), Max = 22, Stroke = 0.14, ZIndex = 4, Parent = tile })
	if spec.Parent then
		tile.Parent = spec.Parent
	end
	return tile
end

-- Active boost icon with a multiplier ("X2") and an optional timer above it.
-- spec: Name, Icon | Glyph, Count, Timer, Size, LayoutOrder, Parent
function UIKit.BoostIcon(spec): Frame
	local frame = UIKit.new("Frame", { Name = spec.Name or "Boost", Size = spec.Size or UDim2.fromScale(1, 1), Position = spec.Position or UDim2.fromScale(0.5, 0.5), LayoutOrder = spec.LayoutOrder or 0 })
	UIKit.new("UIAspectRatioConstraint", { AspectRatio = 1, Parent = frame })
	if spec.Icon then
		UIKit.new("ImageLabel", { Name = "Icon", Image = spec.Icon, Size = UDim2.fromScale(0.9, 0.9), ZIndex = 2, Parent = frame })
	else
		UIKit.Text({ Name = "Icon", Text = spec.Glyph or "?", Size = UDim2.fromScale(0.85, 0.85), Max = 100, Stroke = 0.04, Parent = frame })
	end
	if spec.Count then
		UIKit.Text({ Name = "Count", Text = spec.Count, AlignX = "Right", Size = UDim2.fromScale(0.75, 0.36), Position = UDim2.fromScale(1.08, 0.98), AnchorPoint = Vector2.new(1, 1), Max = 30, Stroke = 0.14, ZIndex = 3, Parent = frame })
	end
	if spec.Timer then
		UIKit.Text({ Name = "Timer", Text = spec.Timer, Weight = "ExtraBold", Size = UDim2.fromScale(1.5, 0.28), Position = UDim2.fromScale(0.5, 1.14), Max = 22, Stroke = 0.14, ZIndex = 3, Parent = frame })
	end
	if spec.Parent then
		frame.Parent = spec.Parent
	end
	return frame
end

-- Full-width announcement strip with faded edges ("NEW BRAINROT / Chef Crabacadabra").
-- spec: Name, Title, Subtitle, Hint (string or false), Gradient ("TextPurple"), Size, Position, ZIndex, Parent
-- Children: Title, Subtitle, Hint, Viewport (put a model in it for a 3D preview).
function UIKit.Toast(spec): Frame
	local z = spec.ZIndex or 10
	local strip = UIKit.new("Frame", { Name = spec.Name or "Toast", Size = spec.Size or UDim2.fromScale(1, 0.22), Position = spec.Position or UDim2.fromScale(0.5, 0.5), BackgroundColor3 = BLACK, BackgroundTransparency = 0, ZIndex = z })
	local fade = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.22, 0.4),
		NumberSequenceKeypoint.new(0.78, 0.4),
		NumberSequenceKeypoint.new(1, 1),
	})
	UIKit.Gradient(strip, { Flat = BLACK }, 0, fade)
	for _, y in { 0, 1 } do
		local line = UIKit.new("Frame", { Name = "Line", Size = UDim2.new(1, 0, 0, 2), Position = UDim2.fromScale(0.5, y), BackgroundTransparency = 0, ZIndex = z, Parent = strip })
		UIKit.Gradient(line, { Flat = WHITE }, 0, NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.35), NumberSequenceKeypoint.new(1, 1) }))
	end
	UIKit.new("ViewportFrame", { Name = "Viewport", BackgroundTransparency = 1, Size = UDim2.fromScale(0.22, 1.7), Position = UDim2.fromScale(0.24, 0.5), ZIndex = z + 1, Parent = strip })
	UIKit.FancyText({ Name = "Title", Text = spec.Title or "NEW ITEM", Gradient = spec.Gradient or "TextPurple", Size = UDim2.fromScale(0.5, 0.3), Position = UDim2.fromScale(0.58, 0.25), Max = 48, ZIndex = z + 1, Parent = strip })
	UIKit.Text({ Name = "Subtitle", Text = spec.Subtitle or "Item Name", Size = UDim2.fromScale(0.5, 0.25), Position = UDim2.fromScale(0.58, 0.55), Max = 40, ZIndex = z + 1, Parent = strip })
	if spec.Hint ~= false then
		UIKit.Text({ Name = "Hint", Text = spec.Hint or "(click anywhere to continue)", Weight = "ExtraBold", Color = MUTED, Size = UDim2.fromScale(0.5, 0.16), Position = UDim2.fromScale(0.58, 0.8), Max = 26, ZIndex = z + 1, Parent = strip })
	end
	if spec.Parent then
		strip.Parent = spec.Parent
	end
	return strip
end

-- ════════════════════════════════════════════════════════════════════════════
-- SETTERS (LocalScripts) — state changes without animation; UIMotion animates them.
-- ════════════════════════════════════════════════════════════════════════════

-- Recolours a button / pill / surface (its direct UIGradient + tinted outline if any).
function UIKit.SetColor(target: GuiObject, color)
	local gradient = target:FindFirstChildOfClass("UIGradient")
	if gradient then
		gradient.Color = UIKit.Sequence(color)
	end
	if target:GetAttribute("TintedOutline") then
		local holder = target:FindFirstChild("Container") or target
		local outline = holder:FindFirstChild("Outline")
		if outline then
			local points = UIKit.Sequence(color).Keypoints
			local h, s, v = points[#points].Value:ToHSV()
			outline.Color = Color3.fromHSV(h, math.min(1, s * 1.1), v * 0.42)
		end
	end
	if type(color) == "string" then
		target:SetAttribute("UIKitColor", color)
	end
end

-- Enabled = coloured & clickable, disabled = "Disabled" role colour (layout stays stable).
function UIKit.SetEnabled(button: GuiButton, enabled: boolean, enabledColor: string?)
	button.Active = enabled
	button.AutoButtonColor = false
	button:SetAttribute("Disabled", not enabled)
	if enabledColor then
		button:SetAttribute("EnabledColor", enabledColor)
	end
	UIKit.SetColor(button, if enabled then (button:GetAttribute("EnabledColor") or "Primary") else "Disabled")
end

function UIKit.SetTabSelected(button: GuiButton, selected: boolean)
	UIKit.SetColor(button, if selected then (button:GetAttribute("TabColor") or "Secondary") else "Disabled")
	button:SetAttribute("Selected", selected)
	local title = button:FindFirstChild("Title")
	if title then
		title.TextColor3 = if selected then WHITE else Color3.fromRGB(225, 225, 225)
	end
end

-- Recolours a UIKit.Card for a rarity.
function UIKit.ApplyRarity(card: Instance, rarity: string)
	local info = UIKit.Rarity[rarity] or UIKit.Rarity.Common
	card:SetAttribute("Rarity", rarity)
	local tile = card:FindFirstChild("Tile") or card
	local gradient = tile:FindFirstChildOfClass("UIGradient")
	if gradient then
		gradient.Color = UIKit.Sequence(info.Gradient)
	end
	local outline = tile:FindFirstChild("Outline")
	if outline then
		outline.Color = UIKit.OutlineColor(info.Gradient)
	end
	local label = tile:FindFirstChild("RarityLabel", true)
	if label then
		label.Text = rarity
		local textGradient = label:FindFirstChildOfClass("UIGradient")
		if textGradient then
			textGradient.Color = UIKit.Sequence(info.Text)
		end
	end
end

-- Instant progress update (UIMotion.Numbers.Progress animates it).
function UIKit.SetProgress(bar: Instance, alpha: number, text: string?)
	local fill = bar:FindFirstChild("Fill")
	if fill then
		fill.Size = UDim2.fromScale(math.clamp(alpha, 0, 1), 1)
	end
	local label = bar:FindFirstChild("Label")
	if label and text then
		label.Text = text
	end
end

return UIKit
```
