---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/video-breakdown/examples/IceSlamVFX.luau"
lines: 349
---
> Код из `rstudio-skills/video-breakdown/examples/IceSlamVFX.luau` (2026-12-06, 62ff3a5, 349 строк). Карточка: [[video-breakdown]] · Репозиторий: [[rstudio-skills]]

```lua
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")

local IceSlamVFX = {}

local TEX = {
	Ring = "rbxassetid://18682826321",
	RingBurst = "rbxassetid://126034245450101",
	Spark = "rbxassetid://16878181512",
	Glow = "rbxasset://textures/particles/explosion01_implosion_main.dds",
	Flash = "rbxassetid://16879789169",
	ShockDisc = "rbxassetid://9659008631",
	HitFast = "rbxassetid://13778611432",
	Lines = "rbxassetid://18397737060",
	Starburst = "rbxassetid://17296456452",
	Star = "rbxassetid://137831468",
	Streak = "rbxassetid://8030734851",
	Smoke = "rbxassetid://16867344972",
	SmokeLinger = "rbxassetid://83337784980211",
	Mist = "rbxassetid://117501948203370",
	Crack = "rbxassetid://99911247720869",
	Wind = "rbxassetid://88836910549343",
	Shard = "rbxassetid://123907985773127",
}

local ICE = Color3.fromRGB(128, 200, 255)
local WHITE = Color3.fromRGB(235, 248, 255)
local DEEP = Color3.fromRGB(60, 140, 255)

IceSlamVFX.Timing = {
	Length = 3.2,
	Hit = 0.566,
	Grow = 0.1,
	Shatter = 1.3,
	ShatterSpread = 0.16,
	Linger = 5,
}

IceSlamVFX.Shape = {
	Crystals = 9,
	Inner = 1,
	Outer = 2.6,
	MinHeight = 2,
	MaxHeight = 3.3,
	CenterHeight = 4.2,
}

local function seq(...)
	local points = { ... }
	local keys = {}
	for i = 1, #points, 2 do
		table.insert(keys, NumberSequenceKeypoint.new(points[i], points[i + 1]))
	end
	return NumberSequence.new(keys)
end

local function colors(a: Color3, b: Color3)
	return ColorSequence.new(a, b)
end

local function emitter(parent: Instance, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Rate = 0
	e.LockedToPart = false
	e.LightInfluence = 0
	for key, value in props do
		e[key] = value
	end
	e.Parent = parent
	return e
end

local function flat(props)
	props.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	props.EmissionDirection = Enum.NormalId.Top
	props.Speed = NumberRange.new(0.01)
	props.SpreadAngle = Vector2.zero
	return props
end

local function attachment(parent: Instance, offset: Vector3)
	local a = Instance.new("Attachment")
	a.Position = offset
	a.Parent = parent
	return a
end

local function outBack(x)
	local c1 = 1.7
	return 1 + (c1 + 1) * (x - 1) ^ 3 + c1 * (x - 1) ^ 2
end

local function buildLayers(root: BasePart)
	local ground = attachment(root, Vector3.new(0, 0.05, 0))
	local low = attachment(root, Vector3.new(0, 0.6, 0))
	local L = {}

	L.WindRing = emitter(ground, flat({
		Texture = TEX.Ring, Color = colors(ICE, WHITE), LightEmission = 1, Brightness = 2,
		Lifetime = NumberRange.new(0.5), Size = seq(0, 7, 1, 0.4), Transparency = seq(0, 1, 0.3, 0.2, 1, 0),
	}))
	L.Gather = emitter(low, {
		Texture = TEX.Spark, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 3,
		Shape = Enum.ParticleEmitterShape.Disc, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, ShapePartial = 1,
		Lifetime = NumberRange.new(0.35, 0.45), Speed = NumberRange.new(6, 8),
		Size = seq(0, 0.15, 0.5, 0.3, 1, 0), Transparency = seq(0, 1, 0.2, 0, 1, 0.3),
	})
	L.Orb = emitter(low, {
		Texture = TEX.Glow, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 2,
		Lifetime = NumberRange.new(0.2), Speed = NumberRange.new(0),
		Size = seq(0, 0.5, 1, 2.2), Transparency = seq(0, 0.6, 1, 1),
	})

	L.Flash = emitter(low, {
		Texture = TEX.Flash, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 3,
		Lifetime = NumberRange.new(0.14), Speed = NumberRange.new(0), Size = seq(0, 9, 1, 12),
		Transparency = seq(0, 0.2, 1, 1),
	})
	L.Starburst = emitter(low, {
		Texture = TEX.Starburst, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 2,
		Lifetime = NumberRange.new(0.18), Speed = NumberRange.new(0), Size = seq(0, 2, 1, 7),
		Rotation = NumberRange.new(0, 360), Transparency = seq(0, 0.1, 1, 1),
	})
	L.ShockDisc = emitter(ground, flat({
		Texture = TEX.ShockDisc, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 2,
		Lifetime = NumberRange.new(0.3), Size = seq(0, 1, 1, 9), Transparency = seq(0, 0.2, 1, 1),
	}))
	L.RingBurst = emitter(ground, flat({
		Texture = TEX.RingBurst, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 2,
		Lifetime = NumberRange.new(0.45), Size = seq(0, 2, 1, 9), Transparency = seq(0, 0, 0.7, 0.3, 1, 1),
	}))
	L.HitFast = emitter(ground, flat({
		Texture = TEX.HitFast, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot, Color = colors(ICE, DEEP), LightEmission = 0.6, Brightness = 2,
		Lifetime = NumberRange.new(0.43), Size = seq(0, 1, 1, 10), Rotation = NumberRange.new(0, 360),
		Transparency = seq(0, 0.15, 1, 1),
	}))
	L.Lines = emitter(ground, flat({
		Texture = TEX.Lines, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 2,
		Lifetime = NumberRange.new(0.35, 0.5), Size = seq(0, 1, 1, 6), Rotation = NumberRange.new(0, 360),
		Transparency = seq(0, 0.4, 1, 1),
	}))
	L.Wind = emitter(ground, flat({
		Texture = TEX.Wind, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 1,
		Lifetime = NumberRange.new(0.5), Size = seq(0, 2, 1, 12), Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-120, 120), Transparency = seq(0, 0.6, 1, 1),
	}))
	L.Stars = emitter(low, {
		Texture = TEX.Star, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 4,
		Lifetime = NumberRange.new(0.6, 1), Speed = NumberRange.new(4, 18), Drag = 5,
		SpreadAngle = Vector2.new(100, 100), Size = seq(0, 0.45, 1, 0), Rotation = NumberRange.new(0, 360),
	})
	L.Streaks = emitter(low, {
		Texture = TEX.Streak, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 3,
		Orientation = Enum.ParticleOrientation.VelocityParallel, Lifetime = NumberRange.new(0.2, 0.35),
		Speed = NumberRange.new(18, 32), Drag = 6, SpreadAngle = Vector2.new(80, 80),
		Size = seq(0, 0.35, 1, 0), Squash = seq(0, -1, 1, -1),
	})
	L.Smoke = emitter(ground, {
		Texture = TEX.Smoke, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot, Color = colors(WHITE, ICE), Brightness = 2,
		Lifetime = NumberRange.new(0.5, 0.75), Speed = NumberRange.new(6, 14), Drag = 5,
		SpreadAngle = Vector2.new(80, 80), Size = seq(0, 0.5, 1, 4.5), Rotation = NumberRange.new(0, 360),
		Transparency = seq(0, 0.3, 1, 1),
	})
	L.Linger = emitter(ground, {
		Texture = TEX.SmokeLinger, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.Loop, Color = colors(WHITE, ICE), Brightness = 1.5,
		Lifetime = NumberRange.new(1.6, 2.6), Speed = NumberRange.new(1.5, 4), Drag = 2,
		SpreadAngle = Vector2.new(85, 85), Size = seq(0, 1, 1, 4), Rotation = NumberRange.new(0, 360),
		Transparency = seq(0, 0.6, 0.3, 0.75, 1, 1),
	})
	L.Crack = emitter(ground, flat({
		Texture = TEX.Crack, Color = colors(WHITE, WHITE), Brightness = 2,
		Lifetime = NumberRange.new(2.4), Size = seq(0, 5.5, 0.08, 7, 1, 7), Rotation = NumberRange.new(0, 360),
		Transparency = seq(0, 0.35, 0.7, 0.45, 1, 1),
	}))
	L.Mist = emitter(low, {
		Texture = TEX.Mist, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot, Color = colors(WHITE, ICE), Brightness = 2,
		Lifetime = NumberRange.new(0.9, 1.4), Speed = NumberRange.new(2, 6), Drag = 3,
		SpreadAngle = Vector2.new(70, 70), Size = seq(0, 1.5, 1, 5), Rotation = NumberRange.new(0, 360),
		Transparency = seq(0, 0.45, 1, 1),
	})

	local light = Instance.new("PointLight")
	light.Color = ICE
	light.Range = 12
	light.Brightness = 0
	light.Parent = low
	L.Light = light
	return L
end

local function buildCrystals(folder: Instance, origin: Vector3, template: MeshPart, rng: Random)
	local shape = IceSlamVFX.Shape
	local tm = IceSlamVFX.Timing
	local list = {}
	for i = 0, shape.Crystals do
		local center = i == 0
		local angle = (i / shape.Crystals) * math.pi * 2 + rng:NextNumber(-0.25, 0.25)
		local dir = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local radius = if center then 0 else rng:NextNumber(shape.Inner, shape.Outer)
		local height = if center then shape.CenterHeight else rng:NextNumber(shape.MinHeight, shape.MaxHeight)
		local tilt = if center then 0 else math.rad(rng:NextNumber(18, 42))
		local base = origin + dir * radius - Vector3.new(0, 0.3, 0)
		local pose = CFrame.lookAt(base, base + dir) * CFrame.Angles(-tilt, 0, 0) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
		local part = template:Clone()
		local full = template.Size * (height / template.Size.Y)
		part.Size = full * 0.01
		part.Color = if center then WHITE else ICE
		part.Transparency = 1
		part.Parent = folder
		local shards = emitter(part, {
			Texture = TEX.Shard, Color = colors(WHITE, ICE), LightEmission = 0.4, Brightness = 2,
			Lifetime = NumberRange.new(0.7, 1.1), Speed = NumberRange.new(4, 10), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -35, 0), Drag = 1, Size = seq(0, 0.45, 1, 0.15),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-400, 400),
		})
		local sparks = emitter(part, {
			Texture = TEX.Spark, Color = colors(WHITE, ICE), LightEmission = 1, Brightness = 4,
			Lifetime = NumberRange.new(0.3, 0.5), Speed = NumberRange.new(3, 8), SpreadAngle = Vector2.new(180, 180),
			Drag = 4, Size = seq(0, 0.25, 1, 0),
		})
		table.insert(list, {
			Part = part,
			Full = full,
			Pose = pose,
			Height = height,
			Delay = if center then 0 else rng:NextNumber(0, 0.04),
			Break = tm.Shatter + tm.ShatterSpread * (radius / shape.Outer),
			Shards = shards,
			Sparks = sparks,
			Broken = false,
		})
	end
	return list
end

function IceSlamVFX.Play(origin: Vector3, opts)
	opts = opts or {}
	local template = script:FindFirstChild("Crystal")
	if not template then
		warn("[IceSlamVFX] Crystal template missing")
		return
	end
	local tm = IceSlamVFX.Timing
	local rng = Random.new(opts.seed or os.clock() * 1000)

	local folder = Instance.new("Folder")
	folder.Name = "IceSlamVFX"
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Anchored = true
	root.CanCollide = false
	root.CanQuery = false
	root.CanTouch = false
	root.Transparency = 1
	root.Size = Vector3.one * 0.2
	root.CFrame = CFrame.new(origin)
	root.Parent = folder

	local L = buildLayers(root)
	local crystals = buildCrystals(folder, origin, template, rng)
	folder.Parent = opts.parent or workspace

	local events = {
		{ 0, function()
			L.WindRing:Emit(1)
			L.Gather.Rate = 60
			L.Gather.Enabled = true
		end },
		{ tm.Hit - 0.17, function()
			L.Orb.Rate = 30
			L.Orb.Enabled = true
		end },
		{ tm.Hit, function()
			L.Gather.Enabled = false
			L.Orb.Enabled = false
			L.Flash:Emit(1)
			L.Starburst:Emit(1)
			L.ShockDisc:Emit(1)
			L.RingBurst:Emit(1)
			L.HitFast:Emit(2)
			L.Lines:Emit(3)
			L.Wind:Emit(2)
			L.Stars:Emit(25)
			L.Streaks:Emit(18)
			L.Smoke:Emit(8)
			L.Linger:Emit(6)
			L.Crack:Emit(1)
		end },
		{ tm.Shatter, function()
			L.Mist:Emit(6)
			L.Stars:Emit(15)
			L.Linger:Emit(4)
		end },
	}
	local nextEvent = 1
	local t = 0
	local connection
	connection = RunService.Heartbeat:Connect(function(dt)
		t += dt
		while events[nextEvent] and t >= events[nextEvent][1] do
			local ok, err = pcall(events[nextEvent][2])
			if not ok then
				warn("[IceSlamVFX] " .. tostring(err))
			end
			nextEvent += 1
		end

		local hitLight = if t < tm.Hit then 0.8 * math.clamp((t - 0.3) / 0.26, 0, 1) else 3 * math.clamp(1 - (t - tm.Hit) / 0.55, 0, 1)
		L.Light.Brightness = hitLight

		for _, c in crystals do
			local start = tm.Hit + c.Delay
			if t < start or c.Broken then
				continue
			end
			if t >= c.Break then
				c.Broken = true
				c.Part.Transparency = 1
				c.Shards:Emit(math.floor(4 + c.Height * 2))
				c.Sparks:Emit(6)
				continue
			end
			local grow = outBack(math.clamp((t - start) / tm.Grow, 0, 1))
			local s = c.Full * math.max(grow, 0.01)
			c.Part.Size = s
			c.Part.CFrame = c.Pose * CFrame.new(0, s.Y / 2, 0)
			local white = t >= c.Break - 0.05
			c.Part.Material = if white then Enum.Material.Neon else Enum.Material.Glass
			c.Part.Color = if white then WHITE elseif t < tm.Hit + 0.12 then WHITE:Lerp(ICE, (t - tm.Hit) / 0.12) else ICE
			c.Part.Transparency = if white then 0 else 0.1
		end

		if t >= tm.Length then
			connection:Disconnect()
			Debris:AddItem(folder, tm.Linger)
		end
	end)
	return folder
end

return IceSlamVFX
```
