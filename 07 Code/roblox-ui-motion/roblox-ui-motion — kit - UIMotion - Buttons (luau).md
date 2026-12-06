---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/kit/UIMotion/Buttons.luau"
lines: 342
---
> Код из `rstudio-skills/roblox-ui-motion/kit/UIMotion/Buttons.luau` (2026-12-06, 62ff3a5, 342 строк). Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIMotion.Buttons — наведение / нажатие / клик для ВСЕХ кнопок в PlayerGui (бывший UIEffects).

	Стиль выбирается атрибутом HoverStyle = "Bounce,Shine" (через запятую) или тегом
	HoverStyle_Bounce. Атрибут Scale = false — кнопка без эффектов. HoverIcon = "Icon" — имя
	ребёнка для Icon-стилей. Атрибут Disabled = true — не растёт, при нажатии мотает "нет".

	РАЗМЕР (работает один; не указан — Default):
	  Default  плавно 1.06 / нажатие 0.92      Bounce  пружинит (Elastic)
	  Pulse    дышит, пока курсор на кнопке      NoScale размер не меняется
	ДОПОЛНИТЕЛЬНЫЕ (сколько угодно):
	  Shine    блик пробегает при наведении (кнопки UIKit)
	  Glow     белая подсветка края становится ярче
	  Tilt     слегка наклоняется
	  Ripple   круг расходится от точки клика
	  Punch    после клика пружинит вверх
	  IconSpin / IconWiggle / IconPop — анимация иконки (ребёнок Icon)
	Кнопки UIKit (атрибут UIKitButton) без HoverStyle получают "Default,Shine,Punch".

	Новый стиль: Buttons.RegisterStyle(name, { Kind = "Scale" | "Extra", Enter, Leave, Press, Release, Click })
	Buttons.Attach(button) — вручную (обычно не нужно: WatchPlayerGui ловит всё сам).
	Звуки (необязательны): SoundService.SFX.HoverUI / ClickUI.
]]
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")

local Tween = require(script.Parent.Tween)
local Effects = require(script.Parent.Effects)

local Buttons = {}

local TAG_PREFIX = "HoverStyle_"
local UIKIT_DEFAULT = "Default,Shine,Punch"
local HOVER_SCALE = 1.06
local PRESS_SCALE = 0.92

local sfx = SoundService:FindFirstChild("SFX")
local hoverSound = sfx and sfx:FindFirstChild("HoverUI")
local clickSound = sfx and sfx:FindFirstChild("ClickUI")

local INFO = {
	HoverIn = { Time = 0.16, Style = Enum.EasingStyle.Back },
	HoverOut = { Time = 0.14, Style = Enum.EasingStyle.Quad },
	Press = { Time = 0.07, Style = Enum.EasingStyle.Quad },
	Release = { Time = 0.22, Style = Enum.EasingStyle.Back },
	Elastic = { Time = 0.55, Style = Enum.EasingStyle.Elastic },
	Spin = { Time = 0.45, Style = Enum.EasingStyle.Back },
	Tilt = { Time = 0.2, Style = Enum.EasingStyle.Back },
}

-- ── Контекст кнопки ────────────────────────────────────────────────────────────────────
local Context = {}
Context.__index = Context

function Context.new(button: GuiButton)
	return setmetatable({ Button = button, Hovered = false, Pressed = false }, Context)
end

function Context:GetIcon(): GuiObject?
	if self.Icon == nil then
		local icon = self.Button:FindFirstChild(self.Button:GetAttribute("HoverIcon") or "Icon")
		self.Icon = if icon and icon:IsA("GuiObject") then icon else false
	end
	return self.Icon or nil
end

function Context:IsDisabled(): boolean
	return self.Button:GetAttribute("Disabled") == true
end

-- ── Стили ──────────────────────────────────────────────────────────────────────────
-- Hover и Press — РАЗНЫЕ слои масштаба, поэтому "навёл и нажал" = 1.06 * 0.92 без скачков.
local STYLES = {}

STYLES.Default = {
	Kind = "Scale",
	Enter = function(ctx)
		Tween.Layer(ctx.Button, "Scale", "Hover", HOVER_SCALE, INFO.HoverIn)
	end,
	Leave = function(ctx)
		Tween.Layer(ctx.Button, "Scale", "Hover", 1, INFO.HoverOut)
		Tween.Layer(ctx.Button, "Scale", "Press", 1, INFO.HoverOut)
	end,
	Press = function(ctx)
		Tween.Layer(ctx.Button, "Scale", "Press", PRESS_SCALE, INFO.Press)
	end,
	Release = function(ctx)
		Tween.Layer(ctx.Button, "Scale", "Press", 1, INFO.Release)
	end,
}

STYLES.Bounce = {
	Kind = "Scale",
	Enter = function(ctx)
		Tween.Layer(ctx.Button, "Scale", "Hover", 1.1, INFO.Elastic, 0.96)
	end,
	Leave = function(ctx)
		Tween.Layer(ctx.Button, "Scale", "Hover", 1, INFO.Elastic)
		Tween.Layer(ctx.Button, "Scale", "Press", 1, INFO.HoverOut)
	end,
	Press = function(ctx)
		Tween.Layer(ctx.Button, "Scale", "Press", 0.86, INFO.Press)
	end,
	Release = function(ctx)
		Tween.Layer(ctx.Button, "Scale", "Press", 1, INFO.Elastic)
	end,
}

STYLES.Pulse = {
	Kind = "Scale",
	Enter = function(ctx)
		Effects.Pulse(ctx.Button, 0.07)
	end,
	Leave = function(ctx)
		Effects.Stop(ctx.Button, "Pulse")
		Tween.Layer(ctx.Button, "Scale", "Press", 1, INFO.HoverOut)
	end,
	Press = STYLES.Default.Press,
	Release = STYLES.Default.Release,
}

STYLES.NoScale = { Kind = "Scale" }

STYLES.Shine = {
	Kind = "Extra",
	Enter = function(ctx)
		Effects.Shine(ctx.Button)
	end,
}

STYLES.Glow = {
	Kind = "Extra",
	Enter = function(ctx)
		local holder = ctx.Button:FindFirstChild("Container") or ctx.Button
		local highlight = holder:FindFirstChild("Highlight")
		if highlight then
			Tween.Play(highlight, { Transparency = 0.15 }, "Snap")
		end
	end,
	Leave = function(ctx)
		local holder = ctx.Button:FindFirstChild("Container") or ctx.Button
		local highlight = holder:FindFirstChild("Highlight")
		if highlight then
			Tween.Play(highlight, { Transparency = 0.65 }, "Smooth")
		end
	end,
}

STYLES.Tilt = {
	Kind = "Extra",
	Enter = function(ctx)
		Tween.Layer(ctx.Button, "Rotation", "Tilt", -4, INFO.Tilt)
	end,
	Leave = function(ctx)
		Tween.Layer(ctx.Button, "Rotation", "Tilt", 0, INFO.HoverOut)
	end,
}

STYLES.Punch = {
	Kind = "Extra",
	Click = function(ctx)
		Effects.Punch(ctx.Button, 0.08, 0.3)
	end,
}

STYLES.Ripple = {
	Kind = "Extra",
	Click = function(ctx, position: Vector2?)
		-- Кольцо обрезается только CanvasGroup (обычная обрезка не работает при повороте кнопки),
		-- иначе оно меньше, чтобы не вылезать за кнопку.
		local holder = ctx.Button:FindFirstChild("BG")
		local clipped = holder ~= nil and holder:IsA("CanvasGroup")
		Effects.Ring(if clipped then holder else ctx.Button, position or ctx.Button, { Size = if clipped then 1.6 else 0.9, Time = 0.45, Thickness = 3 })
	end,
}

STYLES.IconSpin = {
	Kind = "Extra",
	Enter = function(ctx)
		local icon = ctx:GetIcon()
		if icon then
			Tween.Layer(icon, "Rotation", "Spin", 360, INFO.Spin, 0, function()
				Tween.SetLayer(icon, "Rotation", "Spin", 0) -- 360° = 0°, тихо сбрасываем
			end)
		end
	end,
}

STYLES.IconWiggle = {
	Kind = "Extra",
	Enter = function(ctx)
		local icon = ctx:GetIcon()
		if icon then
			Tween.Animate(0.5, "Linear", function(alpha)
				Tween.SetLayer(icon, "Rotation", "Wiggle", math.sin(alpha * math.pi * 4) * 14 * (1 - alpha))
			end)
		end
	end,
}

STYLES.IconPop = {
	Kind = "Extra",
	Enter = function(ctx)
		local icon = ctx:GetIcon()
		if icon then
			Tween.Layer(icon, "Scale", "Hover", 1.25, INFO.Elastic)
		end
	end,
	Leave = function(ctx)
		local icon = ctx:GetIcon()
		if icon then
			Tween.Layer(icon, "Scale", "Hover", 1, INFO.HoverOut)
		end
	end,
}

function Buttons.RegisterStyle(name: string, style)
	STYLES[name] = style
end

-- Стили кнопки: атрибут HoverStyle + теги HoverStyle_*; без стиля размера — Default.
local function GetStyles(button: GuiButton)
	local names = {}
	local attribute = button:GetAttribute("HoverStyle")
	if type(attribute) ~= "string" and button:GetAttribute("UIKitButton") then
		attribute = UIKIT_DEFAULT
	end
	if type(attribute) == "string" then
		for _, name in string.split(attribute, ",") do
			table.insert(names, (string.gsub(name, "%s", "")))
		end
	end
	for _, tag in button:GetTags() do
		if string.sub(tag, 1, #TAG_PREFIX) == TAG_PREFIX then
			table.insert(names, string.sub(tag, #TAG_PREFIX + 1))
		end
	end
	local result, hasScale = {}, false
	for _, name in names do
		local style = STYLES[name]
		if not style then
			warn("[UIMotion.Buttons] Неизвестный стиль '" .. name .. "' у " .. button:GetFullName())
		elseif style.Kind ~= "Scale" or not hasScale then
			table.insert(result, style)
			hasScale = hasScale or style.Kind == "Scale"
		end
	end
	if not hasScale then
		table.insert(result, 1, STYLES.Default)
	end
	return result
end

local function Run(ctx, action: string, ...)
	for _, style in GetStyles(ctx.Button) do
		local handler = style[action]
		if handler then
			handler(ctx, ...)
		end
	end
end

local function IsClick(input: InputObject): boolean
	return input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
end

local attached = setmetatable({}, { __mode = "k" })

function Buttons.Attach(button: GuiButton)
	if attached[button] or button:GetAttribute("Scale") == false then
		return
	end
	attached[button] = true
	local ctx = Context.new(button)

	button.MouseEnter:Connect(function()
		ctx.Hovered = true
		if ctx:IsDisabled() then
			return
		end
		if hoverSound then
			hoverSound:Play()
		end
		Run(ctx, "Enter")
	end)
	button.MouseLeave:Connect(function()
		ctx.Hovered = false
		ctx.Pressed = false
		Run(ctx, "Leave")
	end)
	button.InputBegan:Connect(function(input)
		if not IsClick(input) then
			return
		end
		if ctx:IsDisabled() then
			Effects.Shake(button, 0.3, 6)
			return
		end
		ctx.Pressed = true
		if clickSound then
			clickSound:Play()
		end
		Run(ctx, "Press")
	end)
	button.InputEnded:Connect(function(input)
		if IsClick(input) and ctx.Pressed then
			ctx.Pressed = false
			Run(ctx, "Release")
			Run(ctx, "Click", Vector2.new(input.Position.X, input.Position.Y))
		end
	end)
end

local function IsButton(object: Instance): boolean
	return object:IsA("TextButton") or object:IsA("ImageButton")
end

function Buttons.Watch(root: Instance)
	for _, object in root:GetDescendants() do
		if IsButton(object) then
			Buttons.Attach(object)
		end
	end
	root.DescendantAdded:Connect(function(object)
		if IsButton(object) then
			-- defer: клон успевает получить атрибуты и детей
			task.defer(function()
				if object.Parent then
					Buttons.Attach(object)
				end
			end)
		end
	end)
end

function Buttons.WatchPlayerGui()
	Buttons.Watch(Players.LocalPlayer:WaitForChild("PlayerGui"))
end

return Buttons
```
