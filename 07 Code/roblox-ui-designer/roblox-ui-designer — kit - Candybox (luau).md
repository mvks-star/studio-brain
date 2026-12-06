---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/kit/Candybox.luau"
lines: 247
---
> Код из `rstudio-skills/roblox-ui-designer/kit/Candybox.luau` (2026-12-06, 62ff3a5, 247 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```lua
--!strict
-- Candybox theme kit (reference C-28, see reference/theme-candybox.md). Owner's rules (17.11):
--  * every surface: 3 UIStrokes (dark border Outer, white rim Outer offset by the border, soft white Inner),
--    depth UIShadow, static gloss ImageLabel, optional checker (white, gradient transparency top 1 -> bottom 0)
--  * text: TextLabel directly in its parent, UIStroke with LineJoinMode Bevel, no holder frames
--  * every icon = placeholder + Sunray child 1-2 ZIndex below (ScreenGui ZIndexBehavior = Global)
--  * groups: one container + UIListLayout / UIGridLayout, padding in scale only
-- Sizes are scale of the parent; Z is absolute (Global ZIndex).

local C = {}

C.Font = Font.new("rbxasset://fonts/families/FredokaOne.json")
C.Placeholder = "rbxassetid://121789793513013"
C.Sunrays = { "rbxassetid://72235498269874", "rbxassetid://134150243579504" }
C.Gloss = "rbxassetid://112589768271794"
C.Checker = "rbxassetid://4503678079"
C.Rim = Color3.fromHex("#F7FFFF")

local function hex(h: string): Color3
	return Color3.fromHex(h)
end

-- { top, mid, bottom, border (dark), outline (text) }
C.Colors = {
	Cyan = { hex("#27EAFC"), hex("#00CCFF"), hex("#00A4FF"), hex("#05193A"), hex("#001940") },
	Body = { hex("#D8EFF7"), hex("#D8EFF7"), hex("#D8EFF7"), hex("#00213D"), hex("#001940") },
	Green = { hex("#ECFF81"), hex("#ACFE3A"), hex("#68F978"), hex("#0B2800"), hex("#0B3300") },
	Blue = { hex("#7FE6FF"), hex("#22A8FF"), hex("#0A6CE0"), hex("#00213D"), hex("#00213D") },
	Orange = { hex("#FFE07A"), hex("#FFAA2B"), hex("#F07A12"), hex("#301600"), hex("#301600") },
	Red = { hex("#FF8A6A"), hex("#FF4A2B"), hex("#D81E1E"), hex("#3A0000"), hex("#3A0000") },
	Purple = { hex("#F08BFF"), hex("#C040FF"), hex("#8A1FE0"), hex("#1E0040"), hex("#22004A") },
	Grey = { hex("#F2F2F2"), hex("#D0D0D0"), hex("#A8A8A8"), hex("#2A2A2A"), hex("#2A2A2A") },
	Close = { hex("#FF3052"), hex("#F21A40"), hex("#EA0931"), hex("#300005"), hex("#461415") },
	CardPink = { hex("#FF95D7"), hex("#F70E84"), hex("#FA2D34"), hex("#380009"), hex("#3D0707") },
	CardOrange = { hex("#FFD590"), hex("#F8AE57"), hex("#E0975A"), hex("#301600"), hex("#4A2600") },
	CardTan = { hex("#FFC98A"), hex("#E99A55"), hex("#C9713E"), hex("#2F0F00"), hex("#3D1A00") },
	CardPurple = { hex("#D59BFF"), hex("#A040FF"), hex("#6A1FE0"), hex("#1E0040"), hex("#22004A") },
}

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local i = Instance.new(class)
	for k, v in props do
		(i :: any)[k] = v
	end
	if parent then
		i.Parent = parent
	end
	return i
end
C.new = new

local function stroke(parent: Instance, name: string, color: Color3, thickness: number, position: Enum.BorderStrokePosition, offset: number?, transparency: number?)
	return new("UIStroke", {
		Name = name,
		Color = color,
		Thickness = thickness,
		Transparency = transparency or 0,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = position,
		BorderOffset = UDim.new(offset or 0, 0),
		LineJoinMode = Enum.LineJoinMode.Round,
	}, parent)
end

-- Surface: gradient + corner + 3 strokes + UIShadow + gloss + optional checker.
-- opts: Name, Button, Color (C.Colors entry), Size, Position, AnchorPoint, LayoutOrder, Z, Radius (scale of the
--       smaller side, default 0.14), Border (0.05), RimW (0.025), Inner (0.04), Shadow ({Offset, Spread} | false),
--       Checker (bool), Gloss (bool, default true), Diagonal (bool)
function C.Surface(parent: Instance, opts: { [string]: any }): GuiObject
	local c = opts.Color or C.Colors.Green
	local s = new(opts.Button and "TextButton" or "Frame", {
		Name = opts.Name or "Surface",
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
		Size = opts.Size or UDim2.fromScale(1, 1),
		Position = opts.Position or UDim2.new(),
		AnchorPoint = opts.AnchorPoint or Vector2.zero,
		LayoutOrder = opts.LayoutOrder or 0,
		ZIndex = opts.Z or 2,
	}, parent)
	if opts.Button then
		s.Text = ""
		s.AutoButtonColor = false
	end
	new("UIGradient", {
		Rotation = if opts.Diagonal then 45 else 90,
		Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, c[1]), ColorSequenceKeypoint.new(0.4, c[2]), ColorSequenceKeypoint.new(1, c[3]) }),
	}, s)
	new("UICorner", { CornerRadius = UDim.new(opts.Radius or 0.14, 0) }, s)
	local border = opts.Border or 0.05
	stroke(s, "Border", c[4], border, Enum.BorderStrokePosition.Outer)
	stroke(s, "Rim", C.Rim, opts.RimW or 0.025, Enum.BorderStrokePosition.Outer, border)
	stroke(s, "Inner", Color3.new(1, 1, 1), opts.Inner or 0.04, Enum.BorderStrokePosition.Inner, 0, 0.5)
	if opts.Shadow ~= false then
		local sh = opts.Shadow or {}
		new("UIShadow", {
			Color = c[4]:Lerp(Color3.new(0, 0, 0), 0.35),
			BlurRadius = UDim.new(0, 0),
			Offset = sh.Offset or UDim2.new(0, 0, 0.06, 0),
			Spread = sh.Spread or UDim2.new(0.03, 0, 0, 0),
		}, s)
	end
	local z = s.ZIndex
	if opts.Checker then
		local ch = new("ImageLabel", {
			Name = "Checker",
			BackgroundTransparency = 1,
			Image = C.Checker,
			ImageTransparency = 0.82,
			ScaleType = Enum.ScaleType.Tile,
			TileSize = UDim2.fromScale(opts.CheckerTile or 0.5, (opts.CheckerTile or 0.5) * (opts.CheckerAspect or 1)),
			Size = UDim2.fromScale(1, 1),
			ZIndex = z,
		}, s)
		new("UICorner", { CornerRadius = UDim.new(opts.Radius or 0.14, 0) }, ch)
		new("UIGradient", { Rotation = 90, Transparency = NumberSequence.new(1, 0) }, ch)
	end
	if opts.Gloss ~= false then
		local clip = new("Frame", { Name = "GlossClip", BackgroundTransparency = 1, ClipsDescendants = true, Size = UDim2.fromScale(1, 1), ZIndex = z }, s)
		new("UICorner", { CornerRadius = UDim.new(opts.Radius or 0.14, 0) }, clip)
		new("ImageLabel", {
			Name = "Gloss",
			BackgroundTransparency = 1,
			Image = C.Gloss,
			ImageTransparency = 0.35,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.12, 0.35),
			Size = UDim2.fromScale(0.35, 1.6),
			ZIndex = z,
		}, clip)
	end
	return s
end

-- Text: TextLabel directly in the parent, UIStroke (Bevel join). opts: Name, Text, Size, Position, AnchorPoint,
-- LayoutOrder, Z, Color, Outline, Stroke (0.12), Align ("Left"|"Center"|"Right"), Max
function C.Text(parent: Instance, opts: { [string]: any }): TextLabel
	local t = new("TextLabel", {
		Name = opts.Name or "Label",
		BackgroundTransparency = 1,
		Text = opts.Text or "",
		FontFace = C.Font,
		TextColor3 = opts.Color or Color3.new(1, 1, 1),
		TextScaled = true,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment[opts.Align or "Center"],
		Size = opts.Size or UDim2.fromScale(1, 1),
		Position = opts.Position or UDim2.new(),
		AnchorPoint = opts.AnchorPoint or Vector2.zero,
		LayoutOrder = opts.LayoutOrder or 0,
		ZIndex = opts.Z or 10,
	}, parent)
	new("UITextSizeConstraint", { MaxTextSize = opts.Max or 100, MinTextSize = 1 }, t)
	new("UIStroke", {
		Color = opts.Outline or Color3.new(0, 0, 0),
		Thickness = opts.Stroke or 0.12,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		LineJoinMode = Enum.LineJoinMode.Bevel,
	}, t)
	return t
end

-- Icon: placeholder ImageLabel + Sunray child BELOW it (Global ZIndex). opts: Name, Size, Position, AnchorPoint,
-- LayoutOrder, Z, Image, Sunray (1|2|false), RaySize (1.8)
function C.Icon(parent: Instance, opts: { [string]: any }): ImageLabel
	local z = opts.Z or 8
	local i = new("ImageLabel", {
		Name = opts.Name or "Icon",
		BackgroundTransparency = 1,
		Image = opts.Image or C.Placeholder,
		ScaleType = Enum.ScaleType.Fit,
		Size = opts.Size or UDim2.fromScale(0.6, 0.6),
		Position = opts.Position or UDim2.fromScale(0.5, 0.5),
		AnchorPoint = opts.AnchorPoint or Vector2.new(0.5, 0.5),
		LayoutOrder = opts.LayoutOrder or 0,
		ZIndex = z,
	}, parent)
	if opts.Sunray ~= false then
		local r = opts.RaySize or 1.8
		new("ImageLabel", {
			Name = "Sunray",
			BackgroundTransparency = 1,
			Image = C.Sunrays[opts.Sunray or 1],
			ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(r, r),
			ZIndex = z - 1,
		}, i)
	end
	return i
end

-- Container with a list layout. opts: Name, Size, Position, AnchorPoint, LayoutOrder, Z, Direction ("Horizontal"),
-- Padding (scale), HAlign, VAlign, Flex ("SpaceBetween"...), Grid = {Cell = UDim2, Gap = UDim2}
function C.Group(parent: Instance, opts: { [string]: any }): Frame
	local f = new("Frame", {
		Name = opts.Name or "Group",
		BackgroundTransparency = 1,
		Size = opts.Size or UDim2.fromScale(1, 1),
		Position = opts.Position or UDim2.new(),
		AnchorPoint = opts.AnchorPoint or Vector2.zero,
		LayoutOrder = opts.LayoutOrder or 0,
		ZIndex = opts.Z or 2,
	}, parent)
	if opts.Grid then
		new("UIGridLayout", {
			CellSize = opts.Grid.Cell,
			CellPadding = opts.Grid.Gap,
			SortOrder = Enum.SortOrder.LayoutOrder,
			HorizontalAlignment = Enum.HorizontalAlignment[opts.HAlign or "Center"],
			VerticalAlignment = Enum.VerticalAlignment[opts.VAlign or "Center"],
		}, f)
	else
		local l = new("UIListLayout", {
			FillDirection = Enum.FillDirection[opts.Direction or "Horizontal"],
			Padding = UDim.new(opts.Padding or 0.02, 0),
			SortOrder = Enum.SortOrder.LayoutOrder,
			HorizontalAlignment = Enum.HorizontalAlignment[opts.HAlign or "Center"],
			VerticalAlignment = Enum.VerticalAlignment[opts.VAlign or "Center"],
		}, f)
		if opts.Flex then
			if (opts.Direction or "Horizontal") == "Horizontal" then
				l.HorizontalFlex = Enum.UIFlexAlignment[opts.Flex]
			else
				l.VerticalFlex = Enum.UIFlexAlignment[opts.Flex]
			end
		end
	end
	if opts.Pad then
		new("UIPadding", { PaddingLeft = UDim.new(opts.Pad, 0), PaddingRight = UDim.new(opts.Pad, 0), PaddingTop = UDim.new(opts.PadY or opts.Pad, 0), PaddingBottom = UDim.new(opts.PadY or opts.Pad, 0) }, f)
	end
	return f
end

-- Square tile button (Rebirth, Stats...): icon + label directly in the button at {1,0},{0.25,0} / {0,0},{0.825,0}.
function C.Tile(parent: Instance, opts: { [string]: any }): GuiObject
	local c = opts.Color or C.Colors.Blue
	local b = C.Surface(parent, { Name = opts.Name, Button = true, Color = c, LayoutOrder = opts.LayoutOrder, Z = opts.Z or 3, Radius = 0.14, Checker = opts.Checker })
	C.Icon(b, { Size = UDim2.fromScale(0.68, 0.68), Position = UDim2.fromScale(0.5, 0.44), Z = b.ZIndex + 3 })
	C.Text(b, { Name = "Label", Text = opts.Text, Size = UDim2.fromScale(1, 0.25), Position = UDim2.fromScale(0, 0.825), Outline = c[5], Z = b.ZIndex + 5 })
	return b
end

return C
```
