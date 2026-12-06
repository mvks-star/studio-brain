---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/kit/UIMotion/Numbers.luau"
lines: 191
---
> Код из `rstudio-skills/roblox-ui-motion/kit/UIMotion/Numbers.luau` (2026-12-06, 62ff3a5, 191 строк). Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIMotion.Numbers — числа, которые приятно смотреть.

	Numbers.Count(label, value, opts?)
	  Считает от текущего значения (хранится в атрибуте MotionValue) до value.
	  opts: Duration (0.6), Format ("Commas" | "Short" | "Time" | "Plain" | function),
	        Template ('Cash: <font color="#7CFF4F">%s</font>' — куда подставить число),
	        Prefix, Suffix, Pop (true: "удар" масштабом при изменении),
	        Ticks (true: лёгкие толчки, пока цифры бегут),
	        Flash ({ Gain = Color3, Loss = Color3 } — цвет текста при росте/падении, потом назад),
	        Instant (true: без анимации, например первый показ)
	Numbers.Float(container, text, opts?)
	  Всплывающий текст ("+$500", "+1 LEVEL"): выскакивает, улетает вверх и тает.
	  opts: Position (UDim2 | Vector2 | GuiObject), Color (Color3), Gradient (ColorSequence),
	        Size (доля высоты, 0.07), Rise (0.12), Time (1)
	Numbers.Progress(bar, alpha, opts?)
	  Анимирует UIKit.ProgressBar (дочерний Fill). opts: Time, Text (строка), Pop
	Numbers.Format.Commas / Short / Time / Plain — можно использовать отдельно.
]]
local Tween = require(script.Parent.Tween)
local Effects = require(script.Parent.Effects)

local Numbers = {}

local SUFFIXES = { "", "K", "M", "B", "T", "Qd", "Qn" }

Numbers.Format = {
	Plain = function(value: number): string
		return tostring(math.round(value))
	end,
	Commas = function(value: number): string
		local text = tostring(math.round(math.abs(value)))
		local formatted = text:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
		return (if value < 0 then "-" else "") .. formatted
	end,
	Short = function(value: number): string
		local index = 1
		local number = math.abs(value)
		while number >= 1000 and index < #SUFFIXES do
			number /= 1000
			index += 1
		end
		local text = if index == 1 then tostring(math.round(number)) else string.format("%.2f", number):gsub("%.?0+$", "")
		return (if value < 0 then "-" else "") .. text .. SUFFIXES[index]
	end,
	Time = function(value: number): string
		local seconds = math.max(0, math.floor(value))
		local hours = seconds // 3600
		if hours > 0 then
			return string.format("%d:%02d:%02d", hours, (seconds % 3600) // 60, seconds % 60)
		end
		return string.format("%d:%02d", seconds // 60, seconds % 60)
	end,
}

local function Formatter(format)
	if type(format) == "function" then
		return format
	end
	return Numbers.Format[format or "Commas"] or Numbers.Format.Commas
end

local counters = setmetatable({}, { __mode = "k" }) -- [label] = { Handle, BaseColor }

local function Render(label: TextLabel, value: number, opts)
	local text = (opts.Prefix or "") .. Formatter(opts.Format)(value) .. (opts.Suffix or "")
	if opts.Template then
		text = string.format(opts.Template, text)
	end
	label.Text = text
end

function Numbers.Count(label: TextLabel, value: number, opts)
	opts = opts or {}
	local state = counters[label]
	if not state then
		state = { BaseColor = label.TextColor3 }
		counters[label] = state
	end
	if state.Handle then
		state.Handle.Cancel()
		state.Handle = nil
	end

	local from = label:GetAttribute("MotionValue")
	label:SetAttribute("MotionValue", value)
	if opts.Instant or from == nil or from == value then
		Render(label, value, opts)
		return nil
	end

	if opts.Flash then
		local color = if value > from then opts.Flash.Gain else opts.Flash.Loss
		if color then
			label.TextColor3 = color
			Tween.Play(label, { TextColor3 = opts.Flash.Neutral or state.BaseColor }, { Time = (opts.Duration or 0.6) + 0.3 })
		end
	end
	if opts.Pop ~= false then
		Effects.Punch(label, if value > from then 0.18 else 0.1)
	end

	local lastShown = nil
	state.Handle = Tween.Animate(opts.Duration or 0.6, { Style = Enum.EasingStyle.Quart }, function(alpha)
		local current = from + (value - from) * alpha
		Render(label, current, opts)
		-- маленькие толчки, пока число растёт (не чаще, чем меняется текст)
		if opts.Ticks and label.Text ~= lastShown and alpha < 0.9 then
			lastShown = label.Text
			Tween.SetLayer(label, "Scale", "Tick", 1.04)
			Tween.Layer(label, "Scale", "Tick", 1, "Snap")
		end
	end, function()
		Render(label, value, opts)
		state.Handle = nil
	end)
	return state.Handle
end

-- Всплывающий текст. container — любой GuiObject / ScreenGui.
function Numbers.Float(container: GuiBase2d, text: string, opts)
	opts = opts or {}
	local size = container.AbsoluteSize
	local point
	local position = opts.Position
	if typeof(position) == "UDim2" then
		point = Vector2.new(position.X.Scale * size.X + position.X.Offset, position.Y.Scale * size.Y + position.Y.Offset)
	elseif typeof(position) == "Instance" then
		point = position.AbsolutePosition + position.AbsoluteSize / 2 - container.AbsolutePosition
	elseif typeof(position) == "Vector2" then
		point = position - container.AbsolutePosition
	else
		point = size / 2
	end

	local height = size.Y * (opts.Size or 0.07)
	local label = Instance.new("TextLabel")
	label.Name = "FloatText"
	label.BackgroundTransparency = 1
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.Size = UDim2.fromOffset(height * 6, height)
	label.Position = UDim2.fromOffset(point.X, point.Y)
	label.FontFace = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Heavy)
	label.TextScaled = true
	label.Text = text
	label.TextColor3 = opts.Color or Color3.fromRGB(124, 255, 79)
	label.ZIndex = 59
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = math.max(1.5, height * 0.08)
	stroke.Parent = label
	if opts.Gradient then
		local gradient = Instance.new("UIGradient")
		gradient.Color = opts.Gradient
		gradient.Rotation = 90
		gradient.Parent = label
		label.TextColor3 = Color3.new(1, 1, 1)
	end
	label.Parent = container:FindFirstChild("MotionFX") or container

	Effects.Pop(label)
	local duration = opts.Time or 1
	local rise = size.Y * (opts.Rise or 0.12)
	Tween.Play(label, { Position = UDim2.fromOffset(point.X, point.Y - rise) }, { Time = duration, Style = Enum.EasingStyle.Quad })
	Tween.Play(label, { TextTransparency = 1 }, { Time = duration * 0.4, Delay = duration * 0.6 })
	local fade = Tween.Play(stroke, { Transparency = 1 }, { Time = duration * 0.4, Delay = duration * 0.6 })
	fade.Completed:Once(function()
		label:Destroy()
	end)
	return label
end

-- UIKit.ProgressBar: плавно до alpha, с лёгким перелётом.
function Numbers.Progress(bar: Instance, alpha: number, opts)
	opts = opts or {}
	local fill = bar:FindFirstChild("Fill")
	if not fill then
		return nil
	end
	local label = bar:FindFirstChild("Label")
	if label and opts.Text then
		label.Text = opts.Text
	end
	if opts.Pop and label then
		Effects.Punch(label, 0.12)
	end
	return Tween.Play(fill, { Size = UDim2.fromScale(math.clamp(alpha, 0, 1), 1) }, { Time = opts.Time or 0.5, Style = Enum.EasingStyle.Back })
end

return Numbers
```
