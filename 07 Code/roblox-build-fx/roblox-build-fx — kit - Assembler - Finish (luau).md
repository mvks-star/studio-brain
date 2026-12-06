---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-build-fx/kit/Assembler/Finish.luau"
lines: 121
---
> Код из `rstudio-skills/roblox-build-fx/kit/Assembler/Finish.luau` (2026-12-06, 62ff3a5, 121 строк). Карточка: [[roblox-build-fx]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	Finish effects, run after the last piece lands: Finish.<Name>(records, info).
	They move the build's own parts and always put them back exactly.
]]
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local Finish = {}

-- Runs fn(alpha) every frame for `duration` seconds with the parts anchored, then restores them.
local function animate(records, duration, fn)
	local parts = {}
	for _, r in ipairs(records) do
		if r.Part.Parent then
			r.Part.Anchored = true
			table.insert(parts, r)
		end
	end
	local start = os.clock()
	while true do
		local alpha = math.min((os.clock() - start) / duration, 1)
		fn(parts, alpha)
		if alpha >= 1 then
			break
		end
		RunService.Heartbeat:Wait()
	end
	for _, r in ipairs(parts) do
		if r.Part.Parent then
			r.Part.Size = r.Size
			r.Part.CFrame = r.CFrame
			r.Part.Anchored = r.Anchored
		end
	end
end

-- Whole build trembles and settles.
function Finish.Shake(records, info)
	local strength = math.clamp(info.Height * 0.03, 0.15, 0.6)
	local list, cframes = {}, {}
	animate(records, 0.45, function(parts, alpha)
		local fade = (1 - alpha) ^ 2
		local offset = CFrame.new(
			(math.random() - 0.5) * 2 * strength * fade,
			(math.random() - 0.5) * strength * fade,
			(math.random() - 0.5) * 2 * strength * fade
		) * CFrame.Angles(0, math.rad((math.random() - 0.5) * 4 * fade), 0)
		table.clear(list)
		table.clear(cframes)
		for _, r in ipairs(parts) do
			table.insert(list, r.Part)
			-- rotate/offset around the build's base centre
			local pivot = CFrame.new(info.Center.X, info.Min.Y, info.Center.Z)
			table.insert(cframes, pivot * offset * pivot:Inverse() * r.CFrame)
		end
		workspace:BulkMoveTo(list, cframes, Enum.BulkMoveMode.FireCFrameChanged)
	end)
end

-- Whole build squashes and springs back (scaled around its base).
function Finish.Pulse(records, info)
	local base = Vector3.new(info.Center.X, info.Min.Y, info.Center.Z)
	animate(records, 0.5, function(parts, alpha)
		local wave = math.sin(alpha * math.pi * 2) * (1 - alpha) * 0.09
		local scale = Vector3.new(1 + wave, 1 - wave, 1 + wave)
		for _, r in ipairs(parts) do
			local rel = r.CFrame.Position - base
			r.Part.Size = r.Size * (1 + math.abs(wave) * 0.5)
			r.Part.CFrame = r.CFrame.Rotation + base + rel * scale
		end
	end)
end

-- All parts glow white for a moment.
function Finish.Flash(records)
	for _, r in ipairs(records) do
		local part = r.Part
		if part.Parent and part.Transparency < 1 then
			part.Material = Enum.Material.Neon
			part.Color = Color3.new(1, 1, 1)
			local tween = TweenService:Create(part, TweenInfo.new(0.4, Enum.EasingStyle.Quad), { Color = r.Color })
			tween.Completed:Once(function()
				if part.Parent then
					part.Material = r.Material
				end
			end)
			tween:Play()
		end
	end
end

-- Dust cloud around the base.
function Finish.Puff(_, info)
	local holder = Instance.new("Part")
	holder.Name = "AssemblerPuff"
	holder.Anchored = true
	holder.CanCollide = false
	holder.CanQuery = false
	holder.CanTouch = false
	holder.Transparency = 1
	holder.Size = Vector3.new(info.Max.X - info.Min.X, 0.2, info.Max.Z - info.Min.Z)
	holder.Position = Vector3.new(info.Center.X, info.Min.Y + 0.3, info.Center.Z)
	local dust = Instance.new("ParticleEmitter")
	dust.Texture = "rbxasset://textures/particles/smoke_main.dds"
	dust.Color = ColorSequence.new(Color3.fromRGB(235, 225, 210))
	dust.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
	dust.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2), NumberSequenceKeypoint.new(1, 5) })
	dust.Lifetime = NumberRange.new(0.6, 1)
	dust.Speed = NumberRange.new(6, 10)
	dust.SpreadAngle = Vector2.new(180, 10)
	dust.Drag = 4
	dust.Rate = 0
	dust.Parent = holder
	holder.Parent = workspace
	dust:Emit(math.clamp(math.floor(info.Radius * 4), 12, 40))
	Debris:AddItem(holder, 1.5)
end

return Finish
```
