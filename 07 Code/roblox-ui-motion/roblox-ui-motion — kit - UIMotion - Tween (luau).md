---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/kit/UIMotion/Tween.luau"
lines: 283
---
> Код из `rstudio-skills/roblox-ui-motion/kit/UIMotion/Tween.luau` (2026-12-06, 62ff3a5, 283 строк). Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIMotion.Tween — база всех анимаций.

	ПРЕСЕТЫ (везде, где принимается `how`):
	  "Snap" 0.12 Quad   "Smooth" 0.25 Quad   "Pop" 0.35 Back   "Spring" 0.5 Back
	  "Elastic" 0.7 Elastic   "Fade" 0.2 Quad   "Slow" 0.6 Sine InOut   "Linear" 0.3
	  "In" 0.18 Quad In (для исчезновения)
	  Или TweenInfo, число (секунды, Smooth), или { Time, Style, Direction, Repeat, Reverse, Delay }.

	Tween.Play(object, goal, how?, key?) -> Tween
	  Обёртка TweenService: новый твин с тем же key (по умолчанию — имена свойств)
	  отменяет предыдущий на этом объекте. Никаких "дёргающихся" конфликтов.
	Tween.Animate(duration, how, update(alpha), done?, delay?) -> handle { Cancel() }
	  Своя анимация через ОДИН общий Heartbeat (отключается, когда анимаций нет).
	  alpha уже прошла через easing (может быть > 1 у Back/Elastic).

	СЛОИ (масштаб и поворот GuiObject):
	  У объекта один UIScale "MotionScale". Итоговый масштаб = произведение всех слоёв
	  (Open * Hover * Press * Pop ...), поворот = базовый + сумма слоёв. Поэтому hover на
	  карточке, которая сейчас делает pop, не ломает анимацию.
	  Tween.Layer(object, "Scale" | "Rotation", layerName, target, how?, from?) -> handle
	  Tween.SetLayer(object, kind, layerName, value)
	  Tween.GetLayer(object, kind, layerName) -> number
]]
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Tween = {}

local Style = Enum.EasingStyle
local Direction = Enum.EasingDirection

Tween.Presets = {
	Snap = TweenInfo.new(0.12, Style.Quad, Direction.Out),
	Smooth = TweenInfo.new(0.25, Style.Quad, Direction.Out),
	Pop = TweenInfo.new(0.35, Style.Back, Direction.Out),
	Spring = TweenInfo.new(0.5, Style.Back, Direction.Out),
	Elastic = TweenInfo.new(0.7, Style.Elastic, Direction.Out),
	Fade = TweenInfo.new(0.2, Style.Quad, Direction.Out),
	Slow = TweenInfo.new(0.6, Style.Sine, Direction.InOut),
	Linear = TweenInfo.new(0.3, Style.Linear, Direction.InOut),
	In = TweenInfo.new(0.18, Style.Quad, Direction.In),
}

-- "Pop" | TweenInfo | 0.4 | { Time, Style, Direction, Repeat, Reverse, Delay } -> TweenInfo
function Tween.Info(how): TweenInfo
	if typeof(how) == "TweenInfo" then
		return how
	elseif type(how) == "string" then
		return Tween.Presets[how] or error("[UIMotion] unknown tween preset " .. how)
	elseif type(how) == "number" then
		return TweenInfo.new(how, Style.Quad, Direction.Out)
	elseif type(how) == "table" then
		return TweenInfo.new(how.Time or 0.25, how.Style or Style.Quad, how.Direction or Direction.Out, how.Repeat or 0, how.Reverse or false, how.Delay or 0)
	end
	return Tween.Presets.Smooth
end

-- ════════════════════════════════════════════════════════════════════════════
-- TweenService с отменой предыдущего твина
-- ════════════════════════════════════════════════════════════════════════════

local running = setmetatable({}, { __mode = "k" }) -- [Instance] = { [key] = Tween }

local function GoalKey(goal): string
	local names = {}
	for name in goal do
		table.insert(names, name)
	end
	table.sort(names)
	return table.concat(names, ",")
end

function Tween.Play(object: Instance, goal: { [string]: any }, how, key: string?): Tween
	key = key or GoalKey(goal)
	local byKey = running[object]
	if not byKey then
		byKey = {}
		running[object] = byKey
	end
	local previous = byKey[key]
	if previous then
		previous:Cancel()
	end
	local tween = TweenService:Create(object, Tween.Info(how), goal)
	byKey[key] = tween
	tween.Completed:Once(function()
		if byKey[key] == tween then
			byKey[key] = nil
		end
	end)
	tween:Play()
	return tween
end

function Tween.Stop(object: Instance, key: string?)
	local byKey = running[object]
	if not byKey then
		return
	end
	for name, tween in byKey do
		if key == nil or name == key then
			tween:Cancel()
			byKey[name] = nil
		end
	end
end

-- Ждёт конца твина (или отмены).
function Tween.Wait(tween: Tween)
	if tween.PlaybackState == Enum.PlaybackState.Playing or tween.PlaybackState == Enum.PlaybackState.Begin then
		tween.Completed:Wait()
	end
end

-- ════════════════════════════════════════════════════════════════════════════
-- ОБЩИЙ ЦИКЛ АНИМАЦИЙ
-- ════════════════════════════════════════════════════════════════════════════

local animations = {}
local connection: RBXScriptConnection? = nil

local function Step()
	local now = os.clock()
	local index = 1
	while index <= #animations do
		local animation = animations[index]
		local finished = animation.Cancelled
		if not finished and now >= animation.Start then
			local t = math.clamp((now - animation.Start) / animation.Duration, 0, 1)
			local ok, err = pcall(animation.Update, TweenService:GetValue(t, animation.Style, animation.Direction))
			if not ok then
				warn("[UIMotion] animation error:", err)
				animation.Cancelled = true
			end
			finished = t >= 1
		end
		if finished then
			-- swap-remove: порядок анимаций не важен
			animations[index] = animations[#animations]
			animations[#animations] = nil
			if not animation.Cancelled and animation.Done then
				task.spawn(animation.Done)
			end
		else
			index += 1
		end
	end
	if #animations == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

function Tween.Animate(duration: number, how, update: (number) -> (), done: (() -> ())?, delayTime: number?)
	local info = Tween.Info(how)
	local animation = {
		Start = os.clock() + (delayTime or 0),
		Duration = math.max(duration, 1e-3),
		Style = info.EasingStyle,
		Direction = info.EasingDirection,
		Update = update,
		Done = done,
		Cancelled = false,
	}
	table.insert(animations, animation)
	if not connection then
		connection = RunService.Heartbeat:Connect(Step)
	end
	return {
		Cancel = function()
			animation.Cancelled = true
		end,
	}
end

-- ════════════════════════════════════════════════════════════════════════════
-- СЛОИ МАСШТАБА И ПОВОРОТА
-- ════════════════════════════════════════════════════════════════════════════

local states = setmetatable({}, { __mode = "k" }) -- [GuiObject] = state

local function GetState(object: GuiObject)
	local state = states[object]
	if state then
		return state
	end
	-- Берём уже существующий UIScale (старый код мог создать), иначе делаем свой.
	local scale = object:FindFirstChild("MotionScale") or object:FindFirstChildOfClass("UIScale")
	if not scale then
		scale = Instance.new("UIScale")
		scale.Parent = object
	end
	scale.Name = "MotionScale"
	state = {
		UIScale = scale,
		BaseRotation = object.Rotation,
		Layers = { Scale = {}, Rotation = {} },
		Handles = {},
	}
	states[object] = state
	return state
end

local function Apply(object: GuiObject, state)
	local product = 1
	for _, value in state.Layers.Scale do
		product *= value
	end
	state.UIScale.Scale = product
	if state.UsesRotation then
		local sum = 0
		for _, value in state.Layers.Rotation do
			sum += value
		end
		object.Rotation = state.BaseRotation + sum
	end
end

local NEUTRAL = { Scale = 1, Rotation = 0 }

function Tween.GetLayer(object: GuiObject, kind: string, layer: string): number
	local state = states[object]
	local value = state and state.Layers[kind][layer]
	return if value == nil then NEUTRAL[kind] else value
end

function Tween.SetLayer(object: GuiObject, kind: string, layer: string, value: number)
	local state = GetState(object)
	state.UsesRotation = state.UsesRotation or kind == "Rotation"
	local handle = state.Handles[kind .. layer]
	if handle then
		handle.Cancel()
		state.Handles[kind .. layer] = nil
	end
	-- Нейтральные слои убираем, чтобы не копились.
	state.Layers[kind][layer] = if value == NEUTRAL[kind] then nil else value
	Apply(object, state)
end

-- Анимирует один слой от текущего (или from) до target. Предыдущая анимация слоя отменяется.
function Tween.Layer(object: GuiObject, kind: string, layer: string, target: number, how, from: number?, done: (() -> ())?)
	local state = GetState(object)
	state.UsesRotation = state.UsesRotation or kind == "Rotation"
	local key = kind .. layer
	local previous = state.Handles[key]
	if previous then
		previous.Cancel()
	end
	local start = from or Tween.GetLayer(object, kind, layer)
	local info = Tween.Info(how)
	local handle
	handle = Tween.Animate(info.Time, info, function(alpha)
		if not object.Parent then
			handle.Cancel()
			return
		end
		state.Layers[kind][layer] = start + (target - start) * alpha
		Apply(object, state)
	end, function()
		if state.Handles[key] == handle then
			state.Handles[key] = nil
		end
		state.Layers[kind][layer] = if target == NEUTRAL[kind] then nil else target
		Apply(object, state)
		if done then
			done()
		end
	end, info.DelayTime)
	state.Handles[key] = handle
	return handle
end

-- Базовый поворот, если дизайн повернул объект сам (стикер под углом и т.п.).
function Tween.SetBaseRotation(object: GuiObject, rotation: number)
	local state = GetState(object)
	state.BaseRotation = rotation
	Apply(object, state)
end

return Tween
```
