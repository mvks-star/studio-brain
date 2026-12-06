---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-cutscenes/kit/Cutscene/Director.luau"
lines: 321
---
> Код из `rstudio-skills/roblox-cutscenes/kit/Cutscene/Director.luau` (2026-12-06, 62ff3a5, 321 строк). Карточка: [[roblox-cutscenes]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	Cutscene.Director — «режиссёр» одной катсцены. Его получает функция сцены: Run(d, params).
	Всё, что он создаёт (пропсы, тряски, твины, экранные эффекты), он сам убирает в конце —
	даже если сцена упала с ошибкой или её прервали Cutscene.Stop().

	КАМЕРА (Scriptable, свой RenderStep на приоритете Camera; CameraShake добавляется поверх):
	  d:Shot({ Position, LookAt, FOV?, Time? = 0, Easing? = "Sine", Direction? = "InOut", Roll? })
	      Position / LookAt — Vector3 ИЛИ function() -> Vector3 (камера следит за движущимся объектом).
	      Time = 0 — резкая склейка, > 0 — плавный пролёт от текущего кадра. Не блокирует, возвращает Time.
	  d:FOV(fov, time?, easing?)          отдельно менять угол обзора
	  d:FOVPunch(delta, time?)            рывок FOV туда-обратно (удар, рывок вперёд)
	ЭКРАН:   d.FX — ScreenFX (Letterbox, Shade, Flash, Subtitle)
	ТРЯСКА:  d:Shake(intensity, duration, opts?)   (CameraShake, гасится в конце)
	ВРЕМЯ:   d:Wait(seconds) · d:Animate(duration, function(alpha, dt) end) — покадрово, блокирует
	ОБЪЕКТЫ: d:Prop(instance) — положить в мир (папка CutsceneProps, удалится в конце)
	         d:Tween(instance, time, props, easing?, direction?) -> Tween
	МИР:     d:Ground(position) -> Y пола · d:FreeDistance(origin, dir, max) · d:FreeHeight(position, max)
	         d:SafePosition(focus, desired) — точка камеры, не залезающая в стены
	         d:OpenDirection(origin, preferred, need) — куда есть место (preferred, если хватает)
	ИГРОК:   d.Player, d.Character, d.Root, d.Humanoid
	КОНЕЦ:   d:Release(fade?) — вернуть управление (камера, кнопки, UI) с выходом из затемнения;
	         вызывается автоматически, если сцена этого не сделала.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local TweenService = game:GetService("TweenService")

local ScreenFX = require(script.Parent.ScreenFX)
local CameraShake = require(script.Parent.Parent:WaitForChild("CameraShake"))

local Director = {}
Director.__index = Director

local RENDER_NAME = "CutsceneCamera"
local CORE_GUIS = { Enum.CoreGuiType.Backpack, Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Health }

local function Resolve(value)
	if type(value) == "function" then
		return value()
	end
	return value
end

local function Ease(alpha: number, easing: string?, direction: string?): number
	return TweenService:GetValue(alpha, Enum.EasingStyle[easing or "Sine"], Enum.EasingDirection[direction or "InOut"])
end

local function Controls()
	local ok, controls = pcall(function()
		local module = Players.LocalPlayer:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule", 5)
		return require(module):GetControls()
	end)
	return if ok then controls else nil
end

function Director.new(name: string, options: { [string]: any }?)
	local player = Players.LocalPlayer
	local character = player.Character
	local self = setmetatable({}, Director)
	self.Name = name
	self.Options = options or {}
	self.Player = player
	self.Character = character
	self.Root = character and character:FindFirstChild("HumanoidRootPart")
	self.Humanoid = character and character:FindFirstChildOfClass("Humanoid")
	self.Cleanup = {}
	self.Released = false
	return self
end

-- ════════════════════════════════════════════════════════════════════════════
-- НАЧАЛО / КОНЕЦ
-- ════════════════════════════════════════════════════════════════════════════

function Director:Begin()
	local camera = workspace.CurrentCamera
	local options = self.Options
	self.Saved = { CameraType = camera.CameraType, FOV = camera.FieldOfView, Gui = {}, Core = {} }

	self.Player:SetAttribute("InCutscene", true) -- другие системы камеры/HUD могут на это смотреть

	if options.LockControls ~= false then
		self.Controls = Controls()
		if self.Controls then
			self.Controls:Disable()
		end
		if self.Humanoid then
			self.Humanoid:Move(Vector3.zero)
		end
	end
	if options.HideUI ~= false then
		for _, gui in self.Player.PlayerGui:GetChildren() do
			if gui:IsA("ScreenGui") and gui.Enabled then
				gui.Enabled = false
				table.insert(self.Saved.Gui, gui)
			end
		end
		for _, coreType in CORE_GUIS do
			self.Saved.Core[coreType] = StarterGui:GetCoreGuiEnabled(coreType)
			pcall(StarterGui.SetCoreGuiEnabled, StarterGui, coreType, false)
		end
	end

	self.FX = ScreenFX.new()
	self.Props = Instance.new("Folder")
	self.Props.Name = "CutsceneProps"
	self.Props.Parent = workspace

	-- Камера стартует с текущего кадра игрока, чтобы первый пролёт был плавным
	local start = camera.CFrame
	self.CameraPos, self.CameraLook = start.Position, start.Position + start.LookVector * 10
	self.ShotState = { Position = self.CameraPos, LookAt = self.CameraLook, Time = 0, Start = 0, Roll = 0 }
	self.FovState = { From = camera.FieldOfView, To = camera.FieldOfView, Time = 0, Start = 0 }
	self.Fov = camera.FieldOfView
	camera.CameraType = Enum.CameraType.Scriptable
	RunService:BindToRenderStep(RENDER_NAME, Enum.RenderPriority.Camera.Value, function()
		self:_Render()
	end)
end

function Director:_Render()
	local camera = workspace.CurrentCamera
	local now = os.clock()
	local shot = self.ShotState
	local position, look = Resolve(shot.Position), Resolve(shot.LookAt)
	if shot.Time > 0 then
		local alpha = math.clamp((now - shot.Start) / shot.Time, 0, 1)
		if alpha < 1 then
			alpha = Ease(alpha, shot.Easing, shot.Direction)
			position = shot.FromPos:Lerp(position, alpha)
			look = shot.FromLook:Lerp(look, alpha)
		end
	end
	self.CameraPos, self.CameraLook = position, look

	local fov = self.FovState
	local alpha = if fov.Time > 0 then math.clamp((now - fov.Start) / fov.Time, 0, 1) else 1
	self.Fov = fov.From + (fov.To - fov.From) * Ease(alpha, fov.Easing, fov.Direction)

	camera.CFrame = CFrame.lookAt(position, look) * CFrame.Angles(0, 0, math.rad(shot.Roll or 0))
	camera.FieldOfView = self.Fov
end

-- Вернуть игроку управление. fade = секунд выхода из затемнения (полосы и тень уходят).
function Director:Release(fade: number?)
	if self.Released then
		return
	end
	self.Released = true
	fade = fade or 0.5
	local camera = workspace.CurrentCamera
	RunService:UnbindFromRenderStep(RENDER_NAME)
	camera.CameraType = self.Saved.CameraType == Enum.CameraType.Scriptable and Enum.CameraType.Custom or self.Saved.CameraType
	camera.FieldOfView = self.Saved.FOV
	if self.Humanoid then
		camera.CameraSubject = self.Humanoid
	end
	if self.Controls then
		self.Controls:Enable()
	end
	for _, gui in self.Saved.Gui do
		if gui.Parent then
			gui.Enabled = true
		end
	end
	for coreType, enabled in self.Saved.Core do
		pcall(StarterGui.SetCoreGuiEnabled, StarterGui, coreType, enabled)
	end
	self.Player:SetAttribute("InCutscene", nil)

	local fx = self.FX
	fx:Subtitle(nil)
	fx:Letterbox(false, fade)
	fx:Shade(0, fade)
	task.delay(fade + 0.1, function()
		fx:Destroy()
	end)
end

-- Полная уборка (вызывает Cutscene после сцены, при ошибке или Stop).
function Director:Finish()
	for _, cleanup in self.Cleanup do
		pcall(cleanup)
	end
	table.clear(self.Cleanup)
	self:Release(0.3)
	if self.Props then
		self.Props:Destroy()
	end
end

-- ════════════════════════════════════════════════════════════════════════════
-- КАМЕРА
-- ════════════════════════════════════════════════════════════════════════════

function Director:Shot(shot: { [string]: any }): number
	local time = shot.Time or 0
	self.ShotState = {
		Position = shot.Position,
		LookAt = shot.LookAt,
		Time = time,
		Start = os.clock(),
		FromPos = self.CameraPos,
		FromLook = self.CameraLook,
		Easing = shot.Easing,
		Direction = shot.Direction,
		Roll = shot.Roll or 0,
	}
	if shot.FOV then
		self:FOV(shot.FOV, time, shot.Easing, shot.Direction)
	end
	return time
end

function Director:FOV(fov: number, time: number?, easing: string?, direction: string?)
	self.FovState = { From = self.Fov, To = fov, Time = time or 0, Start = os.clock(), Easing = easing, Direction = direction }
end

function Director:FOVPunch(delta: number, time: number?)
	time = time or 0.4
	local base = self.FovState.To
	self:FOV(base + delta, time * 0.3, "Quad", "Out")
	task.delay(time * 0.3, function()
		if self.FovState.To == base + delta then
			self:FOV(base, time * 0.7, "Sine", "InOut")
		end
	end)
end

-- ════════════════════════════════════════════════════════════════════════════
-- ТРЯСКА, ВРЕМЯ, ОБЪЕКТЫ
-- ════════════════════════════════════════════════════════════════════════════

function Director:Shake(intensity: number, duration: number, opts: { [string]: any }?)
	local stop = CameraShake.Shake(intensity, duration, opts)
	table.insert(self.Cleanup, stop)
	return stop
end

function Director:Wait(seconds: number)
	task.wait(seconds)
end

function Director:Animate(duration: number, step: (number, number) -> ())
	local elapsed = 0
	while elapsed < duration do
		local dt = RunService.RenderStepped:Wait()
		elapsed = math.min(elapsed + dt, duration)
		step(elapsed / duration, dt)
	end
end

function Director:Prop(instance: Instance): Instance
	instance.Parent = self.Props
	return instance
end

function Director:Tween(instance: Instance, time: number, props: { [string]: any }, easing: string?, direction: string?): Tween
	local tween = TweenService:Create(instance, TweenInfo.new(time, Enum.EasingStyle[easing or "Quad"], Enum.EasingDirection[direction or "Out"]), props)
	tween:Play()
	table.insert(self.Cleanup, function()
		tween:Cancel()
	end)
	return tween
end

-- ════════════════════════════════════════════════════════════════════════════
-- МИР (лучи игнорируют игрока и пропсы катсцены)
-- ════════════════════════════════════════════════════════════════════════════

function Director:_Params(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { self.Character, self.Props }
	params.IgnoreWater = true
	return params
end

function Director:Ground(position: Vector3): number
	local hit = workspace:Raycast(position + Vector3.new(0, 3, 0), Vector3.new(0, -200, 0), self:_Params())
	return if hit then hit.Position.Y else position.Y - 3
end

function Director:FreeDistance(origin: Vector3, direction: Vector3, max: number): number
	local hit = workspace:Raycast(origin, direction.Unit * max, self:_Params())
	return if hit then (hit.Position - origin).Magnitude else max
end

function Director:FreeHeight(position: Vector3, max: number): number
	return self:FreeDistance(position, Vector3.yAxis, max)
end

function Director:SafePosition(focus: Vector3, desired: Vector3): Vector3
	local offset = desired - focus
	local hit = workspace:Raycast(focus, offset, self:_Params())
	if not hit then
		return desired
	end
	return hit.Position - offset.Unit * 1.5 -- чуть перед стеной
end

function Director:OpenDirection(origin: Vector3, preferred: Vector3, need: number): (Vector3, number)
	local flat = Vector3.new(preferred.X, 0, preferred.Z)
	flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1)
	local best, bestFree = flat, self:FreeDistance(origin, flat, need * 2)
	if bestFree >= need then
		return best, bestFree
	end
	for angle = 45, 315, 45 do
		local direction = (CFrame.Angles(0, math.rad(angle), 0) * flat)
		local free = self:FreeDistance(origin, direction, need * 2)
		if free > bestFree then
			best, bestFree = direction, free
		end
	end
	return best, bestFree
end

return Director
```
