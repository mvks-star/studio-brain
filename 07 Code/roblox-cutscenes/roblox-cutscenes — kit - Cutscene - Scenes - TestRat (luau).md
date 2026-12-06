---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-cutscenes/kit/Cutscene/Scenes/TestRat.luau"
lines: 136
---
> Код из `rstudio-skills/roblox-cutscenes/kit/Cutscene/Scenes/TestRat.luau` (2026-12-06, 62ff3a5, 136 строк). Карточка: [[roblox-cutscenes]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	Тестовая сцена: появляется крыса (падает сверху или вылезает из пола), рычит и бежит на игрока.
	Затемнение — и управление возвращается: игрок убегает.

	params (атрибуты триггера):
	  SpawnStyle = "Auto" | "Drop" | "Rise"   Auto: Drop, если сверху ≥ 40 стадов свободно, иначе Rise
	  Scale = 0.75                            размер крысы (ужимается под потолок автоматически)
	  Model = Instance                        своя модель/меш вместо ReplicatedStorage.RatSkins.Default
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local UP = Vector3.yAxis
local RED = Color3.fromRGB(255, 40, 40)

local Scene = {}
Scene.Options = { HideUI = true, LockControls = true }

function Scene.Run(d, params)
	local fx = d.FX
	local root = d.Root

	-- ── Где разворачивается сцена ───────────────────────────────────────────
	local feet = Vector3.new(root.Position.X, d:Ground(root.Position), root.Position.Z)
	local forward, free = d:OpenDirection(root.Position, root.CFrame.LookVector, 20)
	local right = forward:Cross(UP)
	local distance = math.clamp(free - 8, 12, 24)
	local spot = feet + forward * distance

	-- ── Крыса (визуальная копия, только у этого игрока) ─────────────────────
	local source = params.Model or ReplicatedStorage:WaitForChild("RatSkins"):WaitForChild("Default")
	local rat = source:Clone()
	local ceiling = d:FreeHeight(spot + UP * 0.5, 120)
	local scale = math.min(params.Scale or 0.75, (ceiling - 1) / rat.Size.Y)
	rat.Size *= scale
	rat.Anchored = true
	rat.CanCollide = false
	rat.CanTouch = false
	rat.CanQuery = false
	local size = rat.Size
	local stand = CFrame.lookAt(spot, Vector3.new(feet.X, spot.Y, feet.Z)) + UP * (size.Y / 2)
	local style = params.SpawnStyle or "Auto"
	if style == "Auto" then
		style = if ceiling >= 40 then "Drop" else "Rise"
	end

	-- ── 1. Тревога: полосы, тень, камера отъезжает вбок ─────────────────────
	fx:Letterbox(true, 0.6)
	fx:Shade(0.35, 0.8)
	d:Shot({
		Position = d:SafePosition(root.Position, root.Position + right * 9 + UP * 3 - forward * 5),
		LookAt = spot + UP * 3,
		FOV = 60,
		Time = 1.2,
	})
	d:Shake(0.15, 1.6, { Frequency = 8, FadeIn = 0.5 })
	fx:Subtitle("Something is coming...", 1.3)
	d:Wait(1.4)

	-- ── 2. Появление ────────────────────────────────────────────────────────
	if style == "Drop" then
		rat.CFrame = stand + UP * math.min(ceiling - size.Y, 60)
		d:Prop(rat)
		d:Tween(rat, 0.55, { CFrame = stand }, "Quad", "In")
		d:Wait(0.55)
		d:Shake(1.6, 0.5, { Frequency = 22, FadeOut = 0.4 })
		fx:Flash(Color3.new(1, 1, 1), 0.35)
		d:FOVPunch(-10, 0.4)
	else
		rat.CFrame = stand - UP * (size.Y + 0.5)
		d:Prop(rat)
		d:Shake(0.45, 1.1, { Frequency = 10, FadeIn = 0.2 })
		d:Tween(rat, 1, { CFrame = stand }, "Back", "Out")
		d:Wait(1)
		fx:Flash(Color3.new(1, 1, 1), 0.3, 0.3)
	end
	d:Wait(0.3)

	-- ── 3. Крупный план и рык ───────────────────────────────────────────────
	local head = stand.Position + UP * (size.Y * 0.15) + stand.LookVector * (size.Z * 0.35)
	d:Shot({
		Position = d:SafePosition(head, head + stand.LookVector * (size.Z * 0.5 + 4) + UP * 1 + right * 1.5),
		LookAt = head,
		FOV = 50,
		Time = 0.6,
		Easing = "Quad",
		Direction = "Out",
	})
	d:Wait(0.6)
	d:Tween(rat, 0.15, { Size = size * 1.12 })
	task.delay(0.15, function()
		if rat.Parent then
			d:Tween(rat, 0.4, { Size = size }, "Elastic", "Out")
		end
	end)
	d:Shake(1.1, 0.9, { Frequency = 18 })
	fx:Flash(RED, 0.5, 0.6)
	fx:Shade(0.55, 0.3)
	fx:Subtitle("RUN!", 1.1)
	d:Wait(1)

	-- ── 4. Крыса бежит на игрока, камера за плечом ──────────────────────────
	d:Shot({
		Position = function()
			return root.Position - forward * 9 + UP * 4 + right * 2.5
		end,
		LookAt = function()
			return rat.Position
		end,
		FOV = 80,
		Time = 0.35,
		Easing = "Sine",
		Direction = "Out",
	})
	d:Shake(0.8, 1.3, { Frequency = 16, FadeIn = 1 })
	local from = stand.Position
	local target = Vector3.new(root.Position.X, from.Y, root.Position.Z) + forward * 2
	local blackout = false
	d:Animate(1.2, function(alpha)
		local position = from:Lerp(target, alpha * alpha) -- разгон
		local bob = math.abs(math.sin(alpha * 22)) * 0.6 * scale
		rat.CFrame = CFrame.lookAt(position, position - forward) * CFrame.Angles(math.rad(-6), 0, 0) + UP * bob
		if alpha > 0.85 and not blackout then
			blackout = true
			fx:Flash(RED, 0.2, 0.2)
			fx:Shade(1, 0.15)
		end
	end)

	-- ── 5. Темнота, крыса исчезает, игрок свободен ──────────────────────────
	d:Wait(0.25)
	rat:Destroy()
	d:Release(0.6)
end

return Scene
```
