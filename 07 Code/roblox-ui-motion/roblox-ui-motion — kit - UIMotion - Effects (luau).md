---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/kit/UIMotion/Effects.luau"
lines: 458
---
> Код из `rstudio-skills/roblox-ui-motion/kit/UIMotion/Effects.luau` (2026-12-06, 62ff3a5, 458 строк). Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIMotion.Effects — готовые эффекты.

	ОДНОРАЗОВЫЕ
	  Effects.Pop(obj, delay?, from?)                появление 0 -> 1 с перелётом
	  Effects.Punch(obj, amount?, time?)             быстрый "удар" масштабом и назад
	  Effects.Shake(obj, time?, strength?)           тряска поворотом, затухает (не блокирует)
	  Effects.Shine(obj, time?)                      блик пробегает слева направо (нужен дочерний BG из UIKit)
	  Effects.Flash(container, color?, time?)        вспышка на весь контейнер
	  Effects.Ring(container, position, opts?)       расходящаяся волна-кольцо
	  Effects.Confetti(container, position, opts?)   конфетти во все стороны (пул + один цикл)
	  Effects.Stagger(list, interval, fn)            fn(item, index) с задержкой между элементами
	  position: UDim2 (внутри container), Vector2 (пиксели экрана) или GuiObject (его центр).

	ПОСТОЯННЫЕ (по атрибутам, см. UIMotion; или вручную):
	  Effects.Spin(obj, degPerSec) / Pulse(obj, amount) / Wobble(obj, degrees) / Turntable(viewport, degPerSec)
	  Effects.Stop(obj)
	  Работают в ОДНОМ цикле и только пока объект виден: окно закрыто -> стоят,
	  открыли -> сами поехали. Видимость перепроверяется раз в 0.2 с.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Tween = require(script.Parent.Tween)

local Effects = {}

local WHITE = Color3.new(1, 1, 1)
local VISIBILITY_INTERVAL = 0.2
local CONFETTI_POOL_LIMIT = 300
local CONFETTI_COLORS = {
	Color3.fromRGB(255, 214, 51), Color3.fromRGB(255, 92, 120), Color3.fromRGB(72, 210, 255),
	Color3.fromRGB(120, 255, 90), Color3.fromRGB(196, 110, 255), Color3.fromRGB(255, 255, 255),
}

-- ════════════════════════════════════════════════════════════════════════════
-- ОДНОРАЗОВЫЕ
-- ════════════════════════════════════════════════════════════════════════════

function Effects.Pop(object: GuiObject, delayTime: number?, from: number?)
	Tween.SetLayer(object, "Scale", "Pop", from or 0)
	return Tween.Layer(object, "Scale", "Pop", 1, { Time = 0.42, Style = Enum.EasingStyle.Back, Delay = delayTime or 0 })
end

function Effects.Punch(object: GuiObject, amount: number?, time: number?)
	local peak = 1 + (amount or 0.15)
	local duration = time or 0.28
	return Tween.Animate(duration, { Style = Enum.EasingStyle.Linear }, function(alpha)
		-- быстрый подъём и пружинный возврат: sin с затуханием
		local wave = math.sin(alpha * math.pi * 1.5) * (1 - alpha)
		if object.Parent then
			Tween.SetLayer(object, "Scale", "Punch", 1 + (peak - 1) * wave * 1.6)
		end
	end, function()
		if object.Parent then
			Tween.SetLayer(object, "Scale", "Punch", 1)
		end
	end)
end

function Effects.Shake(object: GuiObject, time: number?, strength: number?)
	local power = strength or 8
	return Tween.Animate(time or 0.4, { Style = Enum.EasingStyle.Linear }, function(alpha)
		if object.Parent then
			Tween.SetLayer(object, "Rotation", "Shake", (math.random() * 2 - 1) * power * (1 - alpha))
		end
	end, function()
		if object.Parent then
			Tween.SetLayer(object, "Rotation", "Shake", 0)
		end
	end)
end

-- Блик (owner 17.11): ImageLabel с глянцевым слэшем (Effects.ShineImage) пролетает слева направо и
-- гаснет. Работает на любой кнопке: картинка лежит в прозрачном клипе ShineClip размером с элемент.
-- Углы клипа берутся из UICorner элемента. Поворот (Tilt/Shake) Roblox не клипует: блик короткий,
-- поэтому вылет за край на 1-2 кадра не заметен.
Effects.ShineImage = "rbxassetid://112589768271794"
function Effects.Shine(object: GuiObject, time: number?)
	local clip = object:FindFirstChild("ShineClip")
	local image
	if not clip then
		clip = Instance.new("Frame")
		clip.Name = "ShineClip"
		clip.BackgroundTransparency = 1
		clip.Size = UDim2.fromScale(1, 1)
		clip.ClipsDescendants = true
		clip.ZIndex = object.ZIndex + 1
		local corner = object:FindFirstChildOfClass("UICorner")
		if corner then
			corner:Clone().Parent = clip
		end
		image = Instance.new("ImageLabel")
		image.Name = "Slash"
		image.BackgroundTransparency = 1
		image.Image = Effects.ShineImage
		image.ScaleType = Enum.ScaleType.Stretch
		image.AnchorPoint = Vector2.new(0.5, 0.5)
		image.Size = UDim2.fromScale(0.45, 1.6)
		image.ZIndex = clip.ZIndex
		image.Parent = clip
		clip.Parent = object
	else
		image = clip:FindFirstChild("Slash")
	end
	local duration = time or 0.45
	image.Position = UDim2.fromScale(-0.3, 0.5)
	image.ImageTransparency = 0.1
	Tween.Play(image, { ImageTransparency = 1 }, { Time = duration, Style = Enum.EasingStyle.Quad, Direction = Enum.EasingDirection.In })
	return Tween.Play(image, { Position = UDim2.fromScale(1.3, 0.5) }, { Time = duration, Style = Enum.EasingStyle.Quad, Direction = Enum.EasingDirection.Out })
end

-- Позиция внутри container в пикселях (от его левого верхнего угла).
local function LocalPoint(container: GuiBase2d, position): Vector2
	local size = container.AbsoluteSize
	if typeof(position) == "UDim2" then
		return Vector2.new(position.X.Scale * size.X + position.X.Offset, position.Y.Scale * size.Y + position.Y.Offset)
	elseif typeof(position) == "Instance" and position:IsA("GuiObject") then
		return position.AbsolutePosition + position.AbsoluteSize / 2 - container.AbsolutePosition
	elseif typeof(position) == "Vector2" then
		return position - container.AbsolutePosition
	end
	return size / 2
end

-- Слой для частиц/вспышек поверх всего в container (создаётся один раз).
local function FxLayer(container: Instance): Frame
	local layer = container:FindFirstChild("MotionFX")
	if not layer then
		layer = Instance.new("Frame")
		layer.Name = "MotionFX"
		layer.BackgroundTransparency = 1
		layer.Size = UDim2.fromScale(1, 1)
		layer.ZIndex = 50
		layer.Active = false
		layer.Parent = container
	end
	return layer
end

function Effects.Flash(container: Instance, color: Color3?, time: number?)
	local flash = Instance.new("Frame")
	flash.Name = "Flash"
	flash.BackgroundColor3 = color or WHITE
	flash.BackgroundTransparency = 0.15
	flash.BorderSizePixel = 0
	flash.Size = UDim2.fromScale(1, 1)
	flash.ZIndex = 60
	flash.Parent = FxLayer(container)
	local tween = Tween.Play(flash, { BackgroundTransparency = 1 }, { Time = time or 0.45, Style = Enum.EasingStyle.Quad })
	tween.Completed:Once(function()
		flash:Destroy()
	end)
	return tween
end

-- Волна: кольцо расширяется и тает. opts: Color, Size (доля меньшей стороны, 0.8), Time, Thickness
function Effects.Ring(container: GuiBase2d, position, opts)
	opts = opts or {}
	local layer = FxLayer(container)
	local point = LocalPoint(container, position)
	local target = math.min(container.AbsoluteSize.X, container.AbsoluteSize.Y) * (opts.Size or 0.8)
	local ring = Instance.new("Frame")
	ring.Name = "Ring"
	ring.BackgroundTransparency = 1
	ring.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.Position = UDim2.fromOffset(point.X, point.Y)
	ring.Size = UDim2.fromOffset(target * 0.15, target * 0.15)
	ring.ZIndex = 55
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = ring
	local stroke = Instance.new("UIStroke")
	stroke.Color = opts.Color or WHITE
	stroke.Thickness = opts.Thickness or 6
	stroke.Parent = ring
	ring.Parent = layer
	local info = { Time = opts.Time or 0.55, Style = Enum.EasingStyle.Quad }
	Tween.Play(ring, { Size = UDim2.fromOffset(target, target) }, info)
	local fade = Tween.Play(stroke, { Transparency = 1, Thickness = 1 }, info)
	fade.Completed:Once(function()
		ring:Destroy()
	end)
	return fade
end

-- ── Конфетти ──────────────────────────────────────────────────────────────────────
-- Все частицы живут в одном массиве и двигаются одним Heartbeat. Фреймы берутся из пула
-- и возвращаются в него (никаких Instance.new / Destroy на каждом взрыве).
local particles = {}
local pool = {}
local confettiConnection: RBXScriptConnection? = nil

local function TakeParticle(): Frame
	local frame = table.remove(pool)
	if frame then
		return frame
	end
	frame = Instance.new("Frame")
	frame.Name = "Confetti"
	frame.BorderSizePixel = 0
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.ZIndex = 58
	return frame
end

local function ReleaseParticle(frame: Frame)
	if #pool < CONFETTI_POOL_LIMIT then
		frame.Visible = false
		table.insert(pool, frame)
	else
		frame:Destroy()
	end
end

local function StepConfetti(dt: number)
	local index = 1
	while index <= #particles do
		local p = particles[index]
		p.Age += dt
		if p.Age >= p.Life or not p.Frame.Parent then
			ReleaseParticle(p.Frame)
			particles[index] = particles[#particles]
			particles[#particles] = nil
		else
			local drag = p.Drag ^ (dt * 60) -- не зависит от FPS
			p.Velocity = Vector2.new(p.Velocity.X * drag, p.Velocity.Y * drag + p.Gravity * dt)
			p.Position += p.Velocity * dt
			p.Rotation += p.Spin * dt
			local flutter = math.sin(p.Age * p.FlutterSpeed + p.Phase)
			local frame = p.Frame
			frame.Position = UDim2.fromOffset(p.Position.X + flutter * p.Flutter, p.Position.Y)
			frame.Rotation = p.Rotation
			-- "переворачивание" бумажки: ширина колеблется
			frame.Size = UDim2.fromOffset(p.Width * math.abs(math.cos(p.Age * p.FlipSpeed)) + 1, p.Height)
			local fadeStart = p.Life * 0.65
			frame.BackgroundTransparency = if p.Age > fadeStart then (p.Age - fadeStart) / (p.Life - fadeStart) else 0
			index += 1
		end
	end
	if #particles == 0 and confettiConnection then
		confettiConnection:Disconnect()
		confettiConnection = nil
	end
end

-- opts: Count (40), Colors ({Color3}), Speed (min,max в долях высоты container в сек: {0.6, 1.4}),
--       Spread (360 градусов), Direction (-90 = вверх), Gravity (1.6 высоты/сек²),
--       Life ({1.1, 1.9}), Size (доля высоты, {0.012, 0.022}), Drag (0.985 за кадр)
function Effects.Confetti(container: GuiBase2d, position, opts)
	opts = opts or {}
	local layer = FxLayer(container)
	local height = math.max(container.AbsoluteSize.Y, 1)
	local origin = LocalPoint(container, position)
	local colors = opts.Colors or CONFETTI_COLORS
	local speed = opts.Speed or { 0.6, 1.4 }
	local life = opts.Life or { 1.1, 1.9 }
	local size = opts.Size or { 0.012, 0.022 }
	local spread = math.rad(opts.Spread or 360)
	local direction = math.rad(opts.Direction or -90)
	local random = Random.new()
	for _ = 1, opts.Count or 40 do
		local angle = direction + (random:NextNumber() - 0.5) * spread
		local velocity = Vector2.new(math.cos(angle), math.sin(angle)) * random:NextNumber(speed[1], speed[2]) * height
		local width = random:NextNumber(size[1], size[2]) * height
		local frame = TakeParticle()
		frame.BackgroundColor3 = colors[random:NextInteger(1, #colors)]
		frame.BackgroundTransparency = 0
		frame.Position = UDim2.fromOffset(origin.X, origin.Y)
		frame.Visible = true
		frame.Parent = layer
		table.insert(particles, {
			Frame = frame,
			Position = origin,
			Velocity = velocity,
			Gravity = (opts.Gravity or 1.6) * height,
			Drag = opts.Drag or 0.985,
			Rotation = random:NextNumber(0, 360),
			Spin = random:NextNumber(-540, 540),
			Width = width,
			Height = width * random:NextNumber(0.45, 0.8),
			Flutter = width * 0.6,
			FlutterSpeed = random:NextNumber(6, 12),
			FlipSpeed = random:NextNumber(5, 11),
			Phase = random:NextNumber(0, math.pi * 2),
			Age = 0,
			Life = random:NextNumber(life[1], life[2]),
		})
	end
	if not confettiConnection then
		confettiConnection = RunService.Heartbeat:Connect(StepConfetti)
	end
end

-- fn(item, index) для каждого элемента с шагом interval (не блокирует).
function Effects.Stagger(list: { any }, interval: number, fn: (any, number) -> ())
	for index, item in list do
		task.delay((index - 1) * interval, fn, item, index)
	end
end

-- ════════════════════════════════════════════════════════════════════════════
-- ПОСТОЯННЫЕ ЭФФЕКТЫ (только пока видно)
-- ════════════════════════════════════════════════════════════════════════════

local ambient = {} -- [GuiObject] = { Spin?, Pulse?, Wobble?, Turntable?, Visible, Phase }
local ambientConnection: RBXScriptConnection? = nil
local sinceVisibilityCheck = math.huge

-- Объект реально на экране: сам и все предки Visible, ScreenGui Enabled, лежит в PlayerGui.
local function IsRendered(object: Instance): boolean
	local node: Instance? = object
	while node do
		if node:IsA("GuiObject") then
			if not node.Visible then
				return false
			end
		elseif node:IsA("LayerCollector") then
			return (node :: any).Enabled and node:IsDescendantOf(Players.LocalPlayer)
		end
		node = node.Parent
	end
	return false
end
Effects.IsRendered = IsRendered

local function StepAmbient(dt: number)
	sinceVisibilityCheck += dt
	local recheck = sinceVisibilityCheck >= VISIBILITY_INTERVAL
	if recheck then
		sinceVisibilityCheck = 0
	end
	local now = os.clock()
	for object, data in ambient do
		if not object.Parent then
			ambient[object] = nil
			continue
		end
		if recheck then
			data.Visible = IsRendered(object)
		end
		if not data.Visible then
			continue
		end
		if data.Spin then
			object.Rotation = (object.Rotation + data.Spin * dt) % 360
		end
		if data.Pulse then
			Tween.SetLayer(object, "Scale", "Pulse", 1 + data.Pulse * (0.5 + 0.5 * math.sin((now + data.Phase) * 4.2)))
		end
		if data.Wobble then
			Tween.SetLayer(object, "Rotation", "Wobble", data.Wobble * math.sin((now + data.Phase) * 2.6))
		end
		if data.Turntable then
			local model = object:FindFirstChildWhichIsA("Model")
			if model then
				model:PivotTo(model:GetPivot() * CFrame.Angles(0, math.rad(data.Turntable * dt), 0))
			end
		end
	end
	if next(ambient) == nil and ambientConnection then
		ambientConnection:Disconnect()
		ambientConnection = nil
	end
end

local function SetAmbient(object: GuiObject, field: string, value: number?)
	local data = ambient[object]
	if not data then
		if value == nil then
			return
		end
		data = { Visible = false, Phase = math.random() * 10 }
		ambient[object] = data
		sinceVisibilityCheck = math.huge -- новое видно сразу в следующем кадре
	end
	data[field] = value
	if field == "Pulse" and value == nil then
		Tween.SetLayer(object, "Scale", "Pulse", 1)
	elseif field == "Wobble" and value == nil then
		Tween.SetLayer(object, "Rotation", "Wobble", 0)
	end
	if not (data.Spin or data.Pulse or data.Wobble or data.Turntable) then
		ambient[object] = nil
	end
	if next(ambient) and not ambientConnection then
		ambientConnection = RunService.Heartbeat:Connect(StepAmbient)
	end
end

function Effects.Spin(object: GuiObject, degreesPerSecond: number?)
	SetAmbient(object, "Spin", degreesPerSecond or 20)
end

function Effects.Pulse(object: GuiObject, amount: number?)
	SetAmbient(object, "Pulse", amount or 0.08)
end

function Effects.Wobble(object: GuiObject, degrees: number?)
	SetAmbient(object, "Wobble", degrees or 6)
end

function Effects.Turntable(viewport: ViewportFrame, degreesPerSecond: number?)
	SetAmbient(viewport, "Turntable", degreesPerSecond or 25)
end

function Effects.Stop(object: GuiObject, field: string?)
	for _, name in { "Spin", "Pulse", "Wobble", "Turntable" } do
		if field == nil or field == name then
			SetAmbient(object, name, nil)
		end
	end
end

-- Атрибуты Spin / Pulse / Wobble / Turntable -> постоянный эффект. Следит и за изменением атрибутов.
local ATTRIBUTES = { "Spin", "Pulse", "Wobble", "Turntable" }
local watched = setmetatable({}, { __mode = "k" })

local function Track(object: Instance)
	if not object:IsA("GuiObject") or watched[object] then
		return
	end
	local any = false
	for _, name in ATTRIBUTES do
		if object:GetAttribute(name) ~= nil then
			any = true
		end
	end
	if not any then
		return
	end
	watched[object] = true
	for _, name in ATTRIBUTES do
		local function Sync()
			local value = object:GetAttribute(name)
			SetAmbient(object, name, if type(value) == "number" and value ~= 0 then value else nil)
		end
		object:GetAttributeChangedSignal(name):Connect(Sync)
		Sync()
	end
end

function Effects.Watch(root: Instance)
	for _, object in root:GetDescendants() do
		Track(object)
	end
	root.DescendantAdded:Connect(function(object)
		task.defer(Track, object) -- клон успевает получить атрибуты
	end)
end

function Effects.WatchPlayerGui()
	Effects.Watch(Players.LocalPlayer:WaitForChild("PlayerGui"))
end

return Effects
```
