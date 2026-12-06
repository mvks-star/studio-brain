---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-cutscenes/kit/CameraShake.luau"
lines: 117
---
> Код из `rstudio-skills/roblox-cutscenes/kit/CameraShake.luau` (2026-12-06, 62ff3a5, 117 строк). Карточка: [[roblox-cutscenes]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	CameraShake — тряска камеры (удар, рык, взрыв, землетрясение). Клиентский модуль.
	Ставится в ReplicatedStorage.Modules.CameraShake. Работает и в обычной игре, и в катсценах.

	Как работает: каждый кадр ПОСЛЕ камеры (RenderPriority.Camera + 1) домножает Camera.CFrame на
	смещение. Камера сама заново считает CFrame каждый кадр, поэтому тряска не «уплывает».
	Несколько трясок складываются. Пока трясок нет — цикл отвязан (0 затрат).

	  CameraShake.Shake(intensity, duration, opts?) -> stop()
	      intensity   сила: 0.2 гул, 0.5 шаги гиганта, 1 удар, 2 взрыв рядом
	      duration    секунд (math.huge = пока не вызовут stop())
	      opts.Frequency = 14   колебаний в секунду (8 — тяжёлый гул, 22 — резкий удар)
	      opts.FadeIn = 0       секунд нарастания
	      opts.FadeOut = 0.4    секунд затухания в конце
	      opts.Rotation = 1     доля вращения (0 = только сдвиг, 2 = сильно «болтает»)
	  CameraShake.Impact(intensity?)          короткий резкий удар (0.35 с)
	  CameraShake.Rumble(intensity?, duration?) длинный низкий гул
	  CameraShake.StopAll()
	  CameraShake.Enabled = true              выключатель (настройка «тряска камеры» в Settings)
]]
local RunService = game:GetService("RunService")

local CameraShake = {}
CameraShake.Enabled = true

local BIND_NAME = "CameraShake"
local shakes = {}
local bound = false
local clock = 0

local function Strength(shake, now: number): number?
	local t = now - shake.Start
	if t >= shake.Duration then
		return nil
	end
	local k = 1
	if shake.FadeIn > 0 and t < shake.FadeIn then
		k = t / shake.FadeIn
	end
	local left = shake.Duration - t
	if shake.FadeOut > 0 and left < shake.FadeOut then
		k = math.min(k, left / shake.FadeOut)
	end
	return shake.Intensity * k
end

local function Step(dt: number)
	clock += dt
	local now = os.clock()
	local offset = Vector3.zero
	local rx, ry, rz = 0, 0, 0
	for index = #shakes, 1, -1 do
		local shake = shakes[index]
		local amount = Strength(shake, now)
		if not amount then
			table.remove(shakes, index)
			continue
		end
		-- math.noise даёт плавные волны в [-0.5, 0.5] — ×2 до [-1, 1]
		local t = clock * shake.Frequency
		local seed = shake.Seed
		offset += Vector3.new(math.noise(t, 0, seed), math.noise(0, t, seed), math.noise(seed, 0, t) * 0.5) * (amount * 2)
		local spin = amount * shake.Rotation * 0.04
		rx += math.noise(t, 7, seed) * spin
		ry += math.noise(7, t, seed) * spin
		rz += math.noise(seed, 7, t) * spin * 0.5
	end
	if #shakes == 0 then
		RunService:UnbindFromRenderStep(BIND_NAME)
		bound = false
		return
	end
	if CameraShake.Enabled then
		local camera = workspace.CurrentCamera
		camera.CFrame *= CFrame.new(offset) * CFrame.Angles(rx, ry, rz)
	end
end

function CameraShake.Shake(intensity: number, duration: number, opts: { [string]: any }?): () -> ()
	local o = opts or {}
	local shake = {
		Intensity = intensity,
		Duration = duration,
		Start = os.clock(),
		Frequency = o.Frequency or 14,
		FadeIn = o.FadeIn or 0,
		FadeOut = math.min(o.FadeOut or 0.4, duration),
		Rotation = o.Rotation or 1,
		Seed = math.random() * 100,
	}
	table.insert(shakes, shake)
	if not bound then
		bound = true
		RunService:BindToRenderStep(BIND_NAME, Enum.RenderPriority.Camera.Value + 1, Step)
	end
	return function()
		-- плавно гасим за 0.2 с вместо резкого обрыва
		local now = os.clock()
		shake.Duration = math.min(shake.Duration, now - shake.Start + 0.2)
		shake.FadeOut = 0.2
	end
end

function CameraShake.Impact(intensity: number?): () -> ()
	return CameraShake.Shake(intensity or 1, 0.35, { Frequency = 22, FadeOut = 0.3 })
end

function CameraShake.Rumble(intensity: number?, duration: number?): () -> ()
	return CameraShake.Shake(intensity or 0.25, duration or 2, { Frequency = 8, FadeIn = 0.3, FadeOut = 0.6, Rotation = 0.5 })
end

function CameraShake.StopAll()
	table.clear(shakes)
end

return CameraShake
```
