---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-cutscenes/kit/Cutscene/ScreenFX.luau"
lines: 131
---
> Код из `rstudio-skills/roblox-cutscenes/kit/Cutscene/ScreenFX.luau` (2026-12-06, 62ff3a5, 131 строк). Карточка: [[roblox-cutscenes]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	Cutscene.ScreenFX — экранные эффекты катсцены. Свой ScreenGui "CutsceneFX" поверх всего UI
	(DisplayOrder 1000, без отступа топбара). Создаётся на время катсцены и удаляется после.

	  fx:Letterbox(on, time?, height?)   кино-полосы сверху и снизу (height = 0.12 экрана)
	  fx:Shade(alpha, time?, color?)     затемнение: 0 = нет, 0.4 = мрачно, 1 = чёрный экран
	  fx:Flash(color?, time?, peak?)     вспышка: мгновенно до peak (0 = непрозрачно) и затухание
	  fx:Subtitle(text?, hold?)          подпись над нижней полосой (nil — спрятать); hold = авто-скрытие
	  fx:Destroy()
	Все функции не блокируют; время по умолчанию 0.5 с.
]]
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local ScreenFX = {}
ScreenFX.__index = ScreenFX

local FONT = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Heavy)

local function Frame(props, parent)
	local frame = Instance.new("Frame")
	frame.BorderSizePixel = 0
	frame.BackgroundColor3 = Color3.new(0, 0, 0)
	for key, value in props do
		(frame :: any)[key] = value
	end
	frame.Parent = parent
	return frame
end

function ScreenFX.new()
	local gui = Instance.new("ScreenGui")
	gui.Name = "CutsceneFX"
	gui.DisplayOrder = 1000
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	pcall(function()
		gui.ScreenInsets = Enum.ScreenInsets.None -- на всю площадь экрана, включая вырезы телефонов
	end)

	local self = setmetatable({}, ScreenFX)
	self.Gui = gui
	self.Shadow = Frame({ Name = "Shade", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 1 }, gui)
	self.Top = Frame({ Name = "TopBar", Size = UDim2.fromScale(1, 0), ZIndex = 3 }, gui)
	self.Bottom = Frame({ Name = "BottomBar", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 0), ZIndex = 3 }, gui)
	self.FlashFrame = Frame({ Name = "Flash", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 5 }, gui)

	local subtitle = Instance.new("TextLabel")
	subtitle.Name = "Subtitle"
	subtitle.AnchorPoint = Vector2.new(0.5, 1)
	subtitle.Position = UDim2.fromScale(0.5, 0.86)
	subtitle.Size = UDim2.fromScale(0.8, 0.07)
	subtitle.BackgroundTransparency = 1
	subtitle.FontFace = FONT
	subtitle.TextColor3 = Color3.new(1, 1, 1)
	subtitle.TextScaled = true
	subtitle.TextTransparency = 1
	subtitle.Text = ""
	subtitle.ZIndex = 4
	local cap = Instance.new("UITextSizeConstraint")
	cap.MaxTextSize = 40
	cap.Parent = subtitle
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 0.12
	stroke.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
	stroke.Transparency = 1
	stroke.Parent = subtitle
	subtitle.Parent = gui
	self.SubtitleLabel = subtitle
	self.SubtitleStroke = stroke
	self.SubtitleToken = 0

	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return self
end

local function Tween(object, time, props, style, direction)
	local tween = TweenService:Create(object, TweenInfo.new(time, style or Enum.EasingStyle.Quad, direction or Enum.EasingDirection.Out), props)
	tween:Play()
	return tween
end

function ScreenFX:Letterbox(on: boolean, time: number?, height: number?)
	local size = UDim2.fromScale(1, if on then (height or 0.12) else 0)
	Tween(self.Top, time or 0.5, { Size = size }, Enum.EasingStyle.Quart)
	Tween(self.Bottom, time or 0.5, { Size = size }, Enum.EasingStyle.Quart)
end

function ScreenFX:Shade(alpha: number, time: number?, color: Color3?)
	if color then
		self.Shadow.BackgroundColor3 = color
	end
	Tween(self.Shadow, time or 0.5, { BackgroundTransparency = 1 - alpha }, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
end

function ScreenFX:Flash(color: Color3?, time: number?, peak: number?)
	local flash = self.FlashFrame
	flash.BackgroundColor3 = color or Color3.new(1, 1, 1)
	flash.BackgroundTransparency = peak or 0
	Tween(flash, time or 0.35, { BackgroundTransparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
end

function ScreenFX:Subtitle(text: string?, hold: number?)
	self.SubtitleToken += 1
	local token = self.SubtitleToken
	local label = self.SubtitleLabel
	if text then
		label.Text = text
		Tween(label, 0.25, { TextTransparency = 0 })
		Tween(self.SubtitleStroke, 0.25, { Transparency = 0 })
	end
	local function Hide()
		if token == self.SubtitleToken and label.Parent then
			Tween(label, 0.3, { TextTransparency = 1 })
			Tween(self.SubtitleStroke, 0.3, { Transparency = 1 })
		end
	end
	if not text then
		Hide()
	elseif hold then
		task.delay(hold, Hide)
	end
end

function ScreenFX:Destroy()
	self.Gui:Destroy()
end

return ScreenFX
```
