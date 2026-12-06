---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/kit/Brickpop.luau"
lines: 414
---
> Код из `rstudio-skills/roblox-ui-designer/kit/Brickpop.luau` (2026-12-06, 62ff3a5, 414 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```lua
--!strict
-- Brickpop theme builder (measured from reference post C-15, see reference/theme-brickpop.md).
-- Square corners, black borders, light-top vertical gradients with a pale top highlight, stud texture,
-- see-through dark body, white heavy text whose dark outline sits lower than the text (offset copy).
-- Hard rule: an element gets EITHER a UIStroke OR a shadow, never both.

local B = {}

B.Font = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy)
B.FontTitle = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.ExtraBold) -- v6: narrower window titles
B.FontBody = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.ExtraBold)
B.Studs = "rbxassetid://82443028083298" -- the owner's stud texture (same as UIKit.Assets.Studs); always use this one
B.Placeholder = "rbxassetid://121789793513013" -- owner: every icon uses this until the final-polish pass

-- Free Creator Store icons that load in any place (image ids, not decal ids).
B.Icons = {
	Coin = "rbxassetid://6020249523",
	Gem = "rbxassetid://15881386850",
	Lock = "rbxassetid://15117261700",
	Check = "rbxassetid://9754130783",
	Gift = "rbxassetid://114440493073627",
	PotionRed = "rbxassetid://116456111858811",
	PotionYellow = "rbxassetid://138418526104607",
	PotionBlue = "rbxassetid://111534208498725",
}

local function hex(h: string): Color3
	return Color3.fromHex(h)
end

-- Colours: { top, bottom, shade (text outline on this surface) }
B.C = {
	Red = { hex("#FF8A8E"), hex("#E51C15"), hex("#3A0003") },
	Close = { hex("#FF2424"), hex("#B00004"), hex("#2B0000") }, -- v6: saturated reference red
	Gold = { hex("#FFE96A"), hex("#FDB02A"), hex("#4A2600") },
	Green = { hex("#F7F65D"), hex("#22F216"), hex("#003D00") },
	Pink = { hex("#F3B2F8"), hex("#E300DE"), hex("#5E0E70"), hex("#DA55F0") }, -- v6: pale top band (0) -> #DA55F0 (0.22) -> #E300DE; shade = title outline
	Magenta = { hex("#F77BFF"), hex("#FD13FE"), hex("#3D0040") },
	Blue = { hex("#8FE3FF"), hex("#1696E8"), hex("#00203D") },
	Grey = { hex("#5A5A5E"), hex("#2E2E32"), hex("#000000") },
	Dark = { hex("#3A3A3E"), hex("#232326"), hex("#000000") },
	Price = { hex("#D4FF1A"), hex("#8CF500"), hex("#003000") }, -- warm lime
	Was = { hex("#FF5A5A"), hex("#E00000"), hex("#000000") },
}
B.Black = hex("#050001")
B.BodyTransparency = 0.28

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
B.new = new

local function gradient(parent: Instance, top: Color3, bottom: Color3, mid: Color3?)
	-- optional mid stop at 0.22 = the pale top band of the reference (v6)
	local seq = if mid
		then ColorSequence.new({ ColorSequenceKeypoint.new(0, top), ColorSequenceKeypoint.new(0.22, mid), ColorSequenceKeypoint.new(1, bottom) })
		else ColorSequence.new(top, bottom)
	return new("UIGradient", { Rotation = 90, Color = seq }, parent)
end

-- Bevel = ONE extra UIStroke with a vertical gradient (white top -> light tint of the surface bottom).
function B.Bevel(parent: GuiObject, c: { Color3 }, thick: number?)
	-- Owner's v4 recipe: the bevel UIStroke sits DIRECTLY on the element next to its black border stroke
	-- (Roblox renders both), BorderStrokePosition Inner, BorderOffset 0, Transparency 0.5. No helper frames.
	local t = thick or 0.07
	local st = new("UIStroke", {
		Name = "BevelStroke",
		Thickness = t,
		Transparency = 0.5,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Inner,
		BorderOffset = UDim.new(0, 0),
		LineJoinMode = Enum.LineJoinMode.Miter,
		Color = Color3.new(1, 1, 1),
	}, parent)
	new("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), c[2]:Lerp(Color3.new(1, 1, 1), 0.35)) }, st)
	return st
end

-- Stud overlay. tile = stud size as a fraction of the SCREEN height, set once the surface has a size.
function B.StudsOn(surface: GuiObject, transparency: number?)
	local img = new("ImageLabel", {
		Name = "Studs",
		BackgroundTransparency = 1,
		Image = B.Studs,
		ImageTransparency = transparency or 0.93,
		ScaleType = Enum.ScaleType.Tile,
		Size = UDim2.fromScale(1, 1),
		ZIndex = surface.ZIndex,
	}, surface)
	local function fit()
		local a = surface.AbsoluteSize
		local cam = workspace.CurrentCamera
		local screenH = cam and cam.ViewportSize.Y or 1080
		local s = screenH * 0.012
		if a.X > 0 and a.Y > 0 then
			img.TileSize = UDim2.fromScale(s / a.X, s / a.Y)
		end
	end
	surface:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	return img
end

-- Coloured surface: gradient + black border (UIStroke) + pale top highlight + optional studs.
-- opts: Name, Class ("Frame"|"TextButton"|"ImageButton"), Position, Size, AnchorPoint, Color (B.C entry),
--       Border (fraction of the smaller side, default 0.04), Highlight (fraction of height, default 0.06),
--       Studs (bool), Z
function B.Surface(parent: Instance, opts: { [string]: any }): GuiObject
	local c = opts.Color or B.C.Gold
	local s = new(opts.Class or "Frame", {
		Name = opts.Name or "Surface",
		Position = opts.Position or UDim2.new(),
		Size = opts.Size or UDim2.fromScale(1, 1),
		AnchorPoint = opts.AnchorPoint or Vector2.zero,
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
		ZIndex = opts.Z or 1,
	}, parent)
	if s:IsA("TextButton") then
		s.Text = ""
		s.AutoButtonColor = false
	end
	gradient(s, c[1], c[2], c[4])
	new("UIStroke", {
		Name = "Border",
		Color = B.Black,
		Thickness = opts.Border or 0.04,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Outer,
		LineJoinMode = Enum.LineJoinMode.Miter,
	}, s)
	if (opts.Highlight or 0.06) > 0 then
		B.Bevel(s, c, opts.Bevel)
	end
	if opts.Studs == true then
		B.StudsOn(s)
	end
	return s
end

-- Text with the reference's outline: visible label has NO stroke; under it a dark copy with a stroke,
-- moved down. opts: Text, Position, Size, AnchorPoint, Color (fill Color3 or B.C entry for gradient),
-- Shade (Color3), Drop (fraction of label height, default 0.08), Stroke (fraction of font size, default 0.12),
-- XAlign, Max (max text size px), Font, Z, RichText
function B.Label(parent: Instance, opts: { [string]: any }): Frame
	local holder = new("Frame", {
		Name = opts.Name or "Label",
		BackgroundTransparency = 1,
		Position = opts.Position or UDim2.new(),
		Size = opts.Size or UDim2.fromScale(1, 1),
		AnchorPoint = opts.AnchorPoint or Vector2.zero,
		ZIndex = opts.Z or 2,
	}, parent)
	local function label(name: string, color: Color3, pos: UDim2, z: number)
		local l = new("TextLabel", {
			Name = name,
			BackgroundTransparency = 1,
			Size = UDim2.fromScale(1, 1),
			Position = pos,
			Text = opts.Text or "",
			RichText = opts.RichText or false,
			FontFace = opts.Font or B.Font,
			TextColor3 = color,
			TextScaled = true,
			TextWrapped = true,
			TextXAlignment = opts.XAlign or Enum.TextXAlignment.Center,
			TextYAlignment = Enum.TextYAlignment.Center,
			LineHeight = opts.LineHeight or 1,
			ZIndex = z,
		}, holder)
		new("UITextSizeConstraint", { MaxTextSize = opts.Max or 100, MinTextSize = 1 }, l)
		return l
	end
	local shade = opts.Shade or B.Black
	local function outline(l: TextLabel)
		new("UIStroke", {
			Color = shade,
			Thickness = opts.Stroke or 0.12,
			StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
			LineJoinMode = Enum.LineJoinMode.Round,
		}, l)
	end
	-- Global rule (17.11): plain UIStroke on the text by default; the offset dark copy only with opts.Shadow = true.
	if opts.Shadow then
		outline(label("Shadow", shade, UDim2.fromScale(0, opts.Drop or 0.05), holder.ZIndex))
	end
	local fill = opts.Color
	local main
	if typeof(fill) == "table" then
		main = label("Text", Color3.new(1, 1, 1), UDim2.new(), holder.ZIndex + 1)
		gradient(main, fill[1], fill[2])
	else
		main = label("Text", fill or Color3.new(1, 1, 1), UDim2.new(), holder.ZIndex + 1)
	end
	if not opts.Shadow then
		outline(main)
	end
	return holder
end

function B.SetText(holder: Instance, text: string)
	for _, l in holder:GetChildren() do
		if l:IsA("TextLabel") then
			l.Text = text
		end
	end
end

function B.Icon(parent: Instance, image: string, opts: { [string]: any }): ImageLabel
	local i = new("ImageLabel", {
		Name = opts.Name or "Icon",
		BackgroundTransparency = 1,
		Image = image,
		Position = opts.Position or UDim2.fromScale(0.5, 0.5),
		Size = opts.Size or UDim2.fromScale(0.6, 0.6),
		AnchorPoint = opts.AnchorPoint or Vector2.new(0.5, 0.5),
		ScaleType = Enum.ScaleType.Fit,
		ZIndex = opts.Z or 3,
		ImageTransparency = opts.Transparency or 0,
	}, parent)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, i)
	return i
end

-- Button: Surface (TextButton) + Label.
function B.Button(parent: Instance, opts: { [string]: any }): GuiObject
	local b = B.Surface(parent, {
		Name = opts.Name or "Button",
		Class = "TextButton",
		Position = opts.Position,
		Size = opts.Size,
		AnchorPoint = opts.AnchorPoint,
		Color = opts.Color or B.C.Green,
		Border = opts.Border or 0.06,
		Highlight = opts.Highlight or 0.08,
		Studs = opts.Studs ~= false,
		Z = opts.Z or 3,
	})
	if opts.Text then
		B.Label(b, {
			Text = opts.Text,
			Position = UDim2.fromScale(0.5, 0.48),
			AnchorPoint = Vector2.new(0.5, 0.5),
			Size = opts.LabelSize or UDim2.fromScale(0.86, 0.62),
			Shade = (opts.Color or B.C.Green)[3],
			Shadow = true, -- Brickpop reference (C-15) shows the offset outline
			Drop = 0.045,
			Max = opts.Max,
			Z = b.ZIndex + 2,
		})
	end
	return b
end

-- Square red close button with a white X.
function B.Close(parent: Instance, opts: { [string]: any }): GuiObject
	local x = B.Button(parent, {
		Name = "Close",
		Color = B.C.Close,
		Position = opts.Position,
		Size = opts.Size,
		AnchorPoint = opts.AnchorPoint or Vector2.new(1, 0.5),
		Text = "X",
		Border = 0.07,
		LabelSize = UDim2.fromScale(0.7, 0.7),
		Studs = false,
		Z = opts.Z or 6,
	})
	-- owner's X recipe: inner bevel dark top -> light bottom, thinner, smaller glyph
	local bs = x:FindFirstChild("BevelStroke") :: UIStroke
	bs.Thickness = 0.05
	;(bs:FindFirstChildOfClass("UIGradient") :: UIGradient).Color = ColorSequence.new(hex("#D00D0D"), hex("#C66062"))
	;(x:FindFirstChild("Label") :: Frame).Size = UDim2.fromScale(0.74, 0.74)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, x)
	return x
end

-- Price corner (owner's template): a rotated green frame with a black stroke, clipped by the row
-- (the row needs ClipsDescendants = true). Only the diagonal edge and the triangle tip show.
function B.PriceWedge(row: GuiObject): Frame
	row.ClipsDescendants = true
	local w = new("Frame", {
		Name = "PriceWedge",
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.fromScale(1.0974, 1.6162),
		Size = UDim2.fromScale(0.2355, 0.9927),
		Rotation = 55,
		ZIndex = row.ZIndex + 1,
	}, row)
	new("UIGradient", { Rotation = -55, Color = ColorSequence.new(B.C.Price[1], B.C.Price[2]) }, w)
	new("UIStroke", { Color = B.Black, Thickness = 0.04, StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, w)
	return w
end

-- Window: see-through dark body with a black border, coloured header (title left, X right).
-- opts: Name, Size (scale of screen), Position, Aspect, Color (header), Title, HeaderShare (default 0.13)
function B.Window(parent: Instance, opts: { [string]: any })
	local w = new("Frame", {
		Name = opts.Name or "Window",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = opts.Position or UDim2.fromScale(0.5, 0.5),
		Size = opts.Size or UDim2.fromScale(0.4, 0.4),
		BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = B.BodyTransparency,
		BorderSizePixel = 0,
		Visible = opts.Visible ~= false,
		ZIndex = 1,
	}, parent)
	new("UIAspectRatioConstraint", { AspectRatio = opts.Aspect or 1.5 }, w)
	new("UIStroke", {
		Name = "Border",
		Color = B.Black,
		Thickness = opts.Border or 0.012,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Outer,
		LineJoinMode = Enum.LineJoinMode.Miter,
	}, w)
	local hs = opts.HeaderShare or 0.13
	local c = opts.Color or B.C.Gold
	-- header surface (its bottom border = the black divider)
	local header = new("Frame", {
		Name = "Header",
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, hs),
		ZIndex = 2,
	}, w)
	gradient(header, c[1], c[2], c[4])
	B.Bevel(header, c)
	B.StudsOn(header)
	B.Label(header, {
		Name = "Title",
		Font = B.FontTitle,
		Text = opts.Title or "Title",
		Position = UDim2.fromScale(opts.TitleX or 0.03, 0.47),
		AnchorPoint = Vector2.new(0, 0.5),
		Size = UDim2.fromScale(0.6, 0.58),
		XAlign = Enum.TextXAlignment.Left,
		Shade = c[3],
		Drop = 0.05,
		Shadow = true,
		Z = 4,
	})
	local close = B.Close(header, {
		Position = UDim2.fromScale(0.985, 0.47),
		Size = UDim2.fromScale(0.1, 0.72),
	})
	local body = new("Frame", {
		Name = "Body",
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0, hs + 0.01),
		Size = UDim2.fromScale(1, 1 - hs - 0.01),
		ZIndex = 2,
	}, w)
	return w, header, body, close
end

-- Progress bar: dark well + gradient fill + label. Returns well, fill.
function B.Progress(parent: Instance, opts: { [string]: any })
	local well = new("Frame", {
		Name = opts.Name or "Progress",
		BackgroundColor3 = hex("#1A1A1D"),
		BorderSizePixel = 0,
		Position = opts.Position,
		Size = opts.Size,
		AnchorPoint = opts.AnchorPoint or Vector2.zero,
		ZIndex = 3,
	}, parent)
	new("UIStroke", {
		Color = B.Black,
		Thickness = 0.12,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		LineJoinMode = Enum.LineJoinMode.Miter,
	}, well)
	local fill = B.Surface(well, {
		Name = "Fill",
		Size = UDim2.fromScale(opts.Value or 0.5, 1),
		Color = opts.Color or B.C.Green,
		Border = 0,
		Highlight = 0.18,
		Studs = false,
		Z = 4,
	})
	;(fill:FindFirstChild("Border") :: UIStroke):Destroy()
	if opts.Text then
		B.Label(well, {
			Name = "Text",
			Text = opts.Text,
			Position = UDim2.fromScale(0.5, 0.5),
			AnchorPoint = Vector2.new(0.5, 0.5),
			Size = UDim2.fromScale(0.9, 0.7),
			Drop = 0.08,
			Z = 6,
		})
	end
	return well, fill
end

return B
```
