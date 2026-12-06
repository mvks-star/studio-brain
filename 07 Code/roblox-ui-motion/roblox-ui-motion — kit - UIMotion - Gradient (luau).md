---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/kit/UIMotion/Gradient.luau"
lines: 417
---
> Код из `rstudio-skills/roblox-ui-motion/kit/UIMotion/Gradient.luau` (2026-12-06, 62ff3a5, 417 строк). Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIMotion.Gradient — живые градиенты: бегущая радуга, вращение, блик. Подходит для ЛЮБОГО
	UIGradient (фон кнопки, текст, обводка UIStroke), не только для радуги.

	Оптимизация: один общий Heartbeat на все градиенты, обновление Gradient.FPS раз в секунду
	(по умолчанию 30), только пока объект реально виден (окно открыто), пропуск кадра если фаза не
	изменилась. Scroll сдвигает точки ColorSequence по кругу — бесшовно при любом угле и размере,
	без лишних фреймов и CanvasGroup.

	  Gradient.Scroll(g, opts)   цвета бегут по кругу
	      Direction  "Right" | "Left" | "Down" | "Up" | "DownRight" | "UpLeft" | "DownLeft" | "UpRight"
	                 или число = свой угол Rotation (бегут вдоль него)            ("Right")
	      Speed      циклов в секунду: 0.25 = полный круг за 4 с                (0.25)
	      Colors     "Rainbow" | ColorSequence | { Color3 | "#hex", ... }   (текущий g.Color)
	                 Список цветов замыкается сам (последний плавно в первый).
	      Repeat     сколько раз узор помещается в объект                         (1)
	      Mirror     true — узор отражается A→B→A (для двух-трёхцветных градиентов без шва).
	                 ColorSequence с разными крайними цветами отражается автоматически.
	      Rotation   свой угол полос (градусы); направление движения берётся из Direction  (по Direction)
	      Spin       градусов/сек — полосы ещё и поворачиваются, пока бегут (минус = против часовой)
	  Gradient.Spin(g, opts)     крутит Rotation. Speed = градусов/сек, минус = против часовой (90)
	  Gradient.Sweep(g, opts)    гонит Offset от одного края до другого (блик, полоса света)
	      Direction (как у Scroll), Time = 0.8 (секунд на проход), Pause = 1.5 (между проходами),
	      Rotation (угол полосы блика), Spin (градусов/сек, как у Scroll)
	  Общие opts:  Always = true — анимировать и когда не в PlayerGui (BillboardGui в мире)
	  Gradient.Stop(g)           остановить и вернуть исходные Color / Rotation / Offset
	  Gradient.Rainbow           цвета радуги (7 уникальных, замыкаются при Scroll)
	  Gradient.FPS = 30          60 — плавнее, 15 — экономнее (для десятков объектов)

	Атрибуты на самом UIGradient (можно ставить в Studio, работают после UIMotion.Start()):
	  GradientScroll = "Right"   (+ GradientSpeed = 0.25, GradientRepeat = 1, GradientColors = "Rainbow",
	                              GradientRotation = 30, GradientSpin = 20 — бежит И крутится)
	  GradientSpin = 90          (без GradientScroll — только вращение)
	  GradientSweep = "Right"    (+ GradientSpeed = время прохода)

	Пример — радужная кнопка и радужный текст:
	  Gradient.Scroll(button.UIGradient, { Colors = "Rainbow", Direction = "Right", Speed = 0.2 })
	  Gradient.Scroll(label.UIGradient,  { Colors = "Rainbow", Direction = "Left",  Speed = 0.35 })
]]
local RunService = game:GetService("RunService")

local Effects = require(script.Parent.Effects)

local Gradient = {}

Gradient.FPS = 30
Gradient.Rainbow = { "#FF3B3B", "#FF9A2B", "#FFE22B", "#4CFF3A", "#2BD9FF", "#4D6BFF", "#C04DFF" }

local VISIBILITY_INTERVAL = 0.25
local MAX_KEYPOINTS = 20 -- лимит ColorSequence

-- Направление -> { Rotation, знак движения }
local DIRECTIONS = {
	Right = { 0, 1 },
	Left = { 0, -1 },
	Down = { 90, 1 },
	Up = { 90, -1 },
	DownRight = { 45, 1 },
	UpLeft = { 45, -1 },
	DownLeft = { 135, 1 },
	UpRight = { 135, -1 },
}

local function ResolveDirection(direction): (number, number)
	if type(direction) == "number" then
		return direction, 1
	end
	local entry = DIRECTIONS[direction or "Right"]
	assert(entry, "[UIMotion.Gradient] неизвестное направление " .. tostring(direction))
	return entry[1], entry[2]
end

local function ToColor(value): Color3
	if typeof(value) == "Color3" then
		return value
	end
	return Color3.fromHex(value)
end

-- Цвета -> список { t, Color3 } на одном периоде [0, 1).
local function BuildStops(colors, current: ColorSequence, mirror: boolean?): { { any } }
	if colors == "Rainbow" then
		colors = Gradient.Rainbow
	end
	local stops = {}
	if typeof(colors) == "ColorSequence" or colors == nil then
		local points = (colors or current).Keypoints
		local first, last = points[1].Value, points[#points].Value
		local looped = (Vector3.new(first.R, first.G, first.B) - Vector3.new(last.R, last.G, last.B)).Magnitude < 0.01
		if looped and not mirror then
			for index = 1, #points - 1 do
				table.insert(stops, { points[index].Time, points[index].Value })
			end
		else
			-- Отражение: узор на [0, 0.5], обратно на [0.5, 1)
			for _, point in points do
				table.insert(stops, { point.Time * 0.5, point.Value })
			end
			for index = #points - 1, 2, -1 do
				table.insert(stops, { 1 - points[index].Time * 0.5, points[index].Value })
			end
		end
	else
		local list = {}
		for _, value in colors do
			table.insert(list, ToColor(value))
		end
		if mirror then
			for index = #list - 1, 2, -1 do
				table.insert(list, list[index])
			end
		end
		for index, color in list do
			table.insert(stops, { (index - 1) / #list, color })
		end
	end
	return stops
end

local function Tile(stops: { { any } }, count: number): { { any } }
	count = math.clamp(math.floor(count), 1, math.max(1, math.floor((MAX_KEYPOINTS - 2) / #stops)))
	if count == 1 then
		return stops
	end
	local tiled = {}
	for copy = 0, count - 1 do
		for _, stop in stops do
			table.insert(tiled, { (stop[1] + copy) / count, stop[2] })
		end
	end
	return tiled
end

-- Цвет узора в точке u (цикл): между соседними точками.
local function SampleCyclic(stops: { { any } }, u: number): Color3
	local count = #stops
	for index = 1, count do
		local a = stops[index]
		local b = stops[index % count + 1]
		local startTime = a[1]
		local endTime = if index == count then b[1] + 1 else b[1]
		local probe = if u < startTime then u + 1 else u
		if probe >= startTime and probe <= endTime then
			local span = endTime - startTime
			return a[2]:Lerp(b[2], if span > 0 then (probe - startTime) / span else 0)
		end
	end
	return stops[1][2]
end

-- Узор, сдвинутый на phase -> ColorSequence (края 0 и 1 одного цвета, поэтому шва нет).
local function Shifted(stops: { { any } }, phase: number): ColorSequence
	local edge = SampleCyclic(stops, (1 - phase) % 1)
	local points = { ColorSequenceKeypoint.new(0, edge) }
	local count = #stops
	-- после сдвига список — это поворот исходного: ищем, с какой точки начинается
	local start = 1
	for index = 1, count do
		if stops[index][1] + phase >= 1 then
			start = index
			break
		end
	end
	for offset = 0, count - 1 do
		local stop = stops[(start - 1 + offset) % count + 1]
		local time = (stop[1] + phase) % 1
		if time > 0.0005 and time < 0.9995 then
			table.insert(points, ColorSequenceKeypoint.new(time, stop[2]))
		end
	end
	table.insert(points, ColorSequenceKeypoint.new(1, edge))
	return ColorSequence.new(points)
end

-- ════════════════════════════════════════════════════════════════════════════
-- ОБЩИЙ ЦИКЛ
-- ════════════════════════════════════════════════════════════════════════════

local active = {} -- [UIGradient] = state
local connection: RBXScriptConnection? = nil
local accumulated = 0
local sinceVisibilityCheck = math.huge

local function Host(gradient: UIGradient): Instance?
	local parent = gradient.Parent
	if parent and parent:IsA("UIStroke") then
		parent = parent.Parent
	end
	return parent
end

local function Step(dt: number)
	accumulated += dt
	sinceVisibilityCheck += dt
	if accumulated < 1 / Gradient.FPS then
		return
	end
	local step = math.min(accumulated, 0.25)
	accumulated = 0
	local recheck = sinceVisibilityCheck >= VISIBILITY_INTERVAL
	if recheck then
		sinceVisibilityCheck = 0
	end
	for gradient, state in active do
		local host = Host(gradient)
		if not host then
			active[gradient] = nil
			continue
		end
		if recheck then
			state.Visible = state.Always or Effects.IsRendered(host)
		end
		if state.Visible then
			state.Update(gradient, state, step)
		end
	end
	if next(active) == nil and connection then
		connection:Disconnect()
		connection = nil
	end
end

-- Исходный вид градиента (до первого эффекта) — его вернёт Stop. Вызывать ДО изменений.
local function Original(gradient: UIGradient)
	local previous = active[gradient]
	return if previous
		then previous.Original
		else { Color = gradient.Color, Rotation = gradient.Rotation, Offset = gradient.Offset }
end

local function Start(gradient: UIGradient, original, state)
	state.Original = original
	state.Visible = false
	active[gradient] = state
	sinceVisibilityCheck = math.huge -- новое видно уже в следующем обновлении
	if not connection then
		connection = RunService.Heartbeat:Connect(Step)
	end
	return function()
		Gradient.Stop(gradient)
	end
end

-- ════════════════════════════════════════════════════════════════════════════
-- ЭФФЕКТЫ
-- ════════════════════════════════════════════════════════════════════════════

local function UpdateSpinPart(gradient: UIGradient, state, dt: number)
	if state.Spin then
		gradient.Rotation = (gradient.Rotation + state.Spin * dt) % 360
	end
end

local function UpdateScroll(gradient: UIGradient, state, dt: number)
	UpdateSpinPart(gradient, state, dt)
	state.Phase = (state.Phase + state.Speed * dt) % 1
	-- одинаковая фаза (очень медленно / пауза) — ничего не трогаем
	local quantized = math.floor(state.Phase * 2048)
	if quantized == state.LastQuantized then
		return
	end
	state.LastQuantized = quantized
	gradient.Color = Shifted(state.Stops, state.Phase)
end

function Gradient.Scroll(gradient: UIGradient, opts: { [string]: any }?): () -> ()
	local o = opts or {}
	local original = Original(gradient)
	local rotation, sign = ResolveDirection(o.Direction)
	local stops = Tile(BuildStops(o.Colors, original.Color, o.Mirror), o.Repeat or 1)
	gradient.Rotation = o.Rotation or rotation
	gradient.Offset = Vector2.zero
	gradient.Color = Shifted(stops, 0)
	return Start(gradient, original, {
		Update = UpdateScroll,
		Stops = stops,
		Phase = 0,
		Speed = (o.Speed or 0.25) * sign,
		Spin = o.Spin,
		Always = o.Always,
	})
end

local function UpdateSpin(gradient: UIGradient, state, dt: number)
	gradient.Rotation = (gradient.Rotation + state.Speed * dt) % 360
end

function Gradient.Spin(gradient: UIGradient, opts: { [string]: any }?): () -> ()
	local o = opts or {}
	return Start(gradient, Original(gradient), { Update = UpdateSpin, Speed = o.Speed or 90, Always = o.Always })
end

local function UpdateSweep(gradient: UIGradient, state, dt: number)
	UpdateSpinPart(gradient, state, dt)
	state.Clock += dt
	local cycle = state.Time + state.Pause
	local t = (state.Clock % cycle) / state.Time
	if t >= 1 then
		if state.Resting then
			return
		end
		state.Resting = true
		t = 1
	else
		state.Resting = false
	end
	local eased = (1 - math.cos(t * math.pi)) / 2 -- плавный старт и финиш
	gradient.Offset = state.Axis * (-1 + 2 * eased)
end

function Gradient.Sweep(gradient: UIGradient, opts: { [string]: any }?): () -> ()
	local o = opts or {}
	local original = Original(gradient)
	local rotation, sign = ResolveDirection(o.Direction)
	local angle = math.rad(rotation)
	local axis = Vector2.new(math.cos(angle), math.sin(angle)) * sign
	-- диагонали доходят до угла, а не до середины края
	axis /= math.max(math.abs(axis.X), math.abs(axis.Y))
	gradient.Offset = -axis
	if o.Rotation then
		gradient.Rotation = o.Rotation
	end
	return Start(gradient, original, {
		Update = UpdateSweep,
		Axis = axis,
		Time = o.Time or 0.8,
		Pause = o.Pause or 1.5,
		Clock = 0,
		Spin = o.Spin,
		Always = o.Always,
	})
end

function Gradient.Stop(gradient: UIGradient)
	local state = active[gradient]
	if not state then
		return
	end
	active[gradient] = nil
	gradient.Color = state.Original.Color
	gradient.Rotation = state.Original.Rotation
	gradient.Offset = state.Original.Offset
end

function Gradient.IsRunning(gradient: UIGradient): boolean
	return active[gradient] ~= nil
end

-- ════════════════════════════════════════════════════════════════════════════
-- АТРИБУТЫ
-- ════════════════════════════════════════════════════════════════════════════

local ATTRIBUTES = { "GradientScroll", "GradientSpin", "GradientSweep", "GradientSpeed", "GradientRepeat", "GradientColors", "GradientRotation" }
local watched = setmetatable({}, { __mode = "k" })

local function Sync(gradient: UIGradient)
	local scroll = gradient:GetAttribute("GradientScroll")
	local spin = gradient:GetAttribute("GradientSpin")
	local sweep = gradient:GetAttribute("GradientSweep")
	local speed = gradient:GetAttribute("GradientSpeed")
	local rotation = gradient:GetAttribute("GradientRotation")
	local spinning = if type(spin) == "number" and spin ~= 0 then spin else nil
	if scroll then
		Gradient.Scroll(gradient, {
			Direction = scroll,
			Speed = speed,
			Repeat = gradient:GetAttribute("GradientRepeat"),
			Colors = gradient:GetAttribute("GradientColors"),
			Rotation = rotation,
			Spin = spinning,
		})
	elseif sweep then
		Gradient.Sweep(gradient, { Direction = sweep, Time = speed, Rotation = rotation, Spin = spinning })
	elseif spinning then
		Gradient.Spin(gradient, { Speed = spinning })
	else
		Gradient.Stop(gradient)
	end
end

local function Track(object: Instance)
	if not object:IsA("UIGradient") or watched[object] then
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
		object:GetAttributeChangedSignal(name):Connect(function()
			Sync(object)
		end)
	end
	Sync(object)
end

function Gradient.Watch(root: Instance)
	for _, object in root:GetDescendants() do
		Track(object)
	end
	root.DescendantAdded:Connect(function(object)
		task.defer(Track, object)
	end)
end

function Gradient.WatchPlayerGui()
	Gradient.Watch(game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui"))
end

return Gradient
```
