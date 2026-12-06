---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/video-breakdown/examples/IceSlam.luau"
lines: 439
---
> Код из `rstudio-skills/video-breakdown/examples/IceSlam.luau` (2026-12-06, 62ff3a5, 439 строк). Карточка: [[video-breakdown]] · Репозиторий: [[rstudio-skills]]

```lua
local ContentProvider = game:GetService("ContentProvider")
local RunService = game:GetService("RunService")

local IceSlam = {}
IceSlam.__index = IceSlam

local TEX = {
	Glow = "rbxassetid://867619398",
	Haze = "rbxassetid://14248735103",
	Crack = "rbxassetid://93520831389146",
	Star = "rbxassetid://8120666025",
}

task.spawn(function()
	local list = {}
	for _, id in TEX do
		table.insert(list, id)
	end
	local ok, err = pcall(ContentProvider.PreloadAsync, ContentProvider, list)
	if not ok then
		warn("[IceSlam] preload failed: " .. tostring(err))
	end
end)

local C = {
	White = Color3.fromRGB(240, 250, 255),
	Ice = Color3.fromRGB(25, 85, 255),
	IceLight = Color3.fromRGB(95, 160, 255),
	Core = Color3.fromRGB(215, 240, 255),
	Glow = Color3.fromRGB(150, 205, 255),
	Frost = Color3.fromRGB(225, 242, 255),
}

IceSlam.Timing = {
	Length = 3,
	Hit = 0.566,
	Grow = 0.09,
	Cool = 0.72,
	Shatter = 1.3,
	ShatterSpread = 0.08,
	FrostEnd = 2.7,
	ShardGravity = 30,
}

IceSlam.Shape = {
	Spikes = 14,
	Inner = 0.9,
	Outer = 3.2,
	MinHeight = 2.4,
	MaxHeight = 3.8,
	CenterHeight = 4.4,
	Shards = 40,
	PreRing = 3.4,
	ImpactRing = { 1.6, 6.4 },
	Frost = 7.5,
	Debris = 28,
}

local PEAK = Vector3.new(1, 0, -1)
local PPS = 40

local function clamp01(x)
	return math.clamp(x, 0, 1)
end

local function lerp(a, b, x)
	return a + (b - a) * x
end

local function k(t, a, b)
	return clamp01((t - a) / (b - a))
end

local function outCubic(x)
	return 1 - (1 - x) ^ 3
end

local function outBack(x)
	local c1 = 1.7
	local c3 = c1 + 1
	return 1 + c3 * (x - 1) ^ 3 + c1 * (x - 1) ^ 2
end

local function bump(t, a, peak, b)
	if t <= a or t >= b then
		return 0
	end
	if t < peak then
		return (t - a) / (peak - a)
	end
	return 1 - (t - peak) / (b - peak)
end

local function anchored(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
end

local function flat(folder: Instance, name: string)
	local part = Instance.new("Part")
	part.Name = name
	anchored(part)
	part.Transparency = 1
	part.Size = Vector3.new(1, 0.05, 1)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Top
	gui.LightInfluence = 0
	gui.Brightness = 2
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = PPS
	gui.Parent = part
	part.Parent = folder
	return part, gui
end

local function ringElement(folder: Instance, name: string)
	local part, gui = flat(folder, name)
	local strokes = {}
	for i = 1, 2 do
		local frame = Instance.new("Frame")
		frame.BackgroundTransparency = 1
		frame.AnchorPoint = Vector2.new(0.5, 0.5)
		frame.Position = UDim2.fromScale(0.5, 0.5)
		frame.Size = UDim2.fromScale(0.8, 0.8)
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(1, 0)
		corner.Parent = frame
		local stroke = Instance.new("UIStroke")
		stroke.Color = if i == 1 then C.White else C.Glow
		stroke.Parent = frame
		frame.Parent = gui
		strokes[i] = stroke
	end
	return { Part = part, Stroke = strokes[1], Halo = strokes[2] }
end

local function setRing(r, origin: Vector3, radius: number, thickness: number, transparency: number)
	if transparency >= 1 or radius <= 0.01 then
		r.Stroke.Transparency = 1
		r.Halo.Transparency = 1
		return
	end
	local size = (radius / 0.4) + thickness * 4
	r.Part.Size = Vector3.new(size, 0.05, size)
	r.Part.CFrame = CFrame.new(origin + Vector3.new(0, 0.06, 0))
	r.Stroke.Thickness = math.max(thickness * PPS, 1)
	r.Stroke.Transparency = transparency
	r.Halo.Thickness = math.max(thickness * 1.8 * PPS, 2)
	r.Halo.Transparency = 0.85 + 0.15 * transparency
end

local function imageElement(folder: Instance, name: string, image: string)
	local part, gui = flat(folder, name)
	local label = Instance.new("ImageLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Image = image
	label.Parent = gui
	return { Part = part, Image = label }
end

local function setImage(e, origin: Vector3, size: number, transparency: number, color: Color3, rotation: number)
	e.Image.ImageTransparency = transparency
	if transparency >= 1 then
		return
	end
	e.Part.Size = Vector3.new(math.max(size, 0.05), 0.05, math.max(size, 0.05))
	e.Part.CFrame = CFrame.new(origin + Vector3.new(0, 0.04, 0)) * CFrame.Angles(0, rotation, 0)
	e.Image.ImageColor3 = color
end

local function spriteElement(folder: Instance, adornee: BasePart, image: string)
	local gui = Instance.new("BillboardGui")
	gui.Adornee = adornee
	gui.LightInfluence = 0
	gui.Brightness = 2
	gui.Size = UDim2.fromScale(1, 1)
	local label = Instance.new("ImageLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Image = image
	label.Parent = gui
	gui.Parent = folder
	return { Gui = gui, Image = label }
end

local function setSprite(s, offset: Vector3, size: number, transparency: number, color: Color3, rotation: number?)
	s.Gui.Enabled = transparency < 1 and size > 0.01
	if not s.Gui.Enabled then
		return
	end
	s.Gui.StudsOffsetWorldSpace = offset
	s.Gui.StudsOffset = Vector3.new(0, 0, size * 0.5)
	s.Gui.Size = UDim2.fromScale(size, size)
	s.Image.ImageTransparency = transparency
	s.Image.ImageColor3 = color
	s.Image.Rotation = rotation or 0
end

local function pyramidParts(list, base: CFrame, height: number, width: number, toneA: string, toneB: string)
	local half = width / 2
	for i = 0, 3 do
		local offset = -Vector3.new(PEAK.X * half / 2, -height / 2, PEAK.Z * half / 2)
		local rel = base * CFrame.Angles(0, math.rad(90 * i), 0) * CFrame.new(offset)
		table.insert(list, { Size = Vector3.new(half, height, half), Rel = rel, Tone = if i % 2 == 0 then toneA else toneB })
	end
end

function IceSlam.new(origin: Vector3, opts)
	opts = opts or {}
	local self = setmetatable({}, IceSlam)
	local rng = Random.new(opts.seed or 7)
	local shape = IceSlam.Shape
	self.Origin = origin
	self.Scale = opts.scale or 1

	local folder = Instance.new("Folder")
	folder.Name = "IceSlam"
	self.Folder = folder

	local root = Instance.new("Part")
	root.Name = "Root"
	anchored(root)
	root.Transparency = 1
	root.Size = Vector3.one * 0.2
	root.CFrame = CFrame.new(origin)
	root.Parent = folder
	self.Root = root

	self.PreRing = ringElement(folder, "PreRing")
	self.ImpactRing = ringElement(folder, "ImpactRing")
	self.Crack = imageElement(folder, "Crack", TEX.Crack)
	self.Snow = imageElement(folder, "Snow", TEX.Glow)
	self.Orb = spriteElement(folder, root, TEX.Glow)
	self.Bloom = spriteElement(folder, root, TEX.Glow)
	self.Haze = spriteElement(folder, root, TEX.Haze)
	self.Flash = spriteElement(folder, root, TEX.Glow)

	self.Spikes = {}
	local count = shape.Spikes
	for i = 0, count do
		local isCenter = i == 0
		local angle = (i / count) * math.pi * 2 + rng:NextNumber(-0.3, 0.3)
		local dir = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local radius = if isCenter then 0 else rng:NextNumber(shape.Inner, shape.Outer)
		local height = if isCenter then shape.CenterHeight else rng:NextNumber(shape.MinHeight, shape.MaxHeight)
		local width = height * rng:NextNumber(0.26, 0.34)
		local tilt = if isCenter then math.rad(3) else math.rad(rng:NextNumber(15, 45))
		local base = dir * radius - Vector3.new(0, 0.2, 0)
		local pose = CFrame.lookAt(base, base + dir) * CFrame.Angles(-tilt, 0, 0) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
		local spec = {}
		pyramidParts(spec, CFrame.new(), height, width, "A", "B")
		local tip = height * 0.24
		pyramidParts(spec, CFrame.new(0, height - tip - 0.02, 0), tip + 0.02, width * 0.24 + 0.02, "Tip", "B")
		local parts = {}
		for _, p in spec do
			local wedge = Instance.new("CornerWedgePart")
			anchored(wedge)
			wedge.Material = Enum.Material.Neon
			wedge.Parent = folder
			table.insert(parts, { Instance = wedge, Size = p.Size, Rel = p.Rel, Tone = p.Tone })
		end
		table.insert(self.Spikes, {
			Pose = pose,
			Height = height,
			Center = isCenter,
			Delay = if isCenter then 0 else rng:NextNumber(0, 0.03),
			Break = IceSlam.Timing.Shatter + IceSlam.Timing.ShatterSpread * (radius / shape.Outer),
			Parts = parts,
		})
	end

	self.Shards = {}
	for i = 1, shape.Shards do
		local spike = self.Spikes[(i % #self.Spikes) + 1]
		local up = spike.Pose.UpVector
		local start = spike.Pose.Position + up * spike.Height * rng:NextNumber(0.2, 0.9)
		local out = Vector3.new(start.X, 0, start.Z)
		out = if out.Magnitude > 0.05 then out.Unit else Vector3.new(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1)).Unit
		local wedge = Instance.new("CornerWedgePart")
		anchored(wedge)
		wedge.Material = Enum.Material.Neon
		local tone = rng:NextNumber()
		wedge.Color = if tone < 0.3 then C.Ice elseif tone < 0.85 then C.IceLight else C.White
		local size = rng:NextNumber(0.18, 0.4)
		wedge.Size = Vector3.new(size, size * 1.6, size)
		wedge.Transparency = 1
		wedge.Parent = folder
		table.insert(self.Shards, {
			Instance = wedge,
			Start = start,
			Velocity = out * rng:NextNumber(1.5, 4) + Vector3.new(0, rng:NextNumber(4, 8), 0),
			Spin = Vector3.new(rng:NextNumber(-9, 9), rng:NextNumber(-9, 9), rng:NextNumber(-9, 9)),
			Born = spike.Break + 0.05,
			Half = size * 0.8,
		})
	end

	self.Debris = {}
	for _ = 1, shape.Debris do
		local angle = rng:NextNumber(0, math.pi * 2)
		local dist = shape.Outer * 0.9 * rng:NextNumber() ^ 0.7
		local wedge = Instance.new("WedgePart")
		anchored(wedge)
		wedge.Material = Enum.Material.Neon
		wedge.Color = if rng:NextNumber() < 0.7 then C.White else C.IceLight
		local size = rng:NextNumber(0.15, 0.45)
		wedge.Size = Vector3.new(size * 0.6, 0.06, size)
		wedge.Transparency = 1
		wedge.Parent = folder
		table.insert(self.Debris, {
			Instance = wedge,
			Offset = CFrame.new(math.cos(angle) * dist, 0.03, math.sin(angle) * dist) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0),
			At = IceSlam.Timing.Shatter + IceSlam.Timing.ShatterSpread * dist / shape.Outer,
		})
	end

	self.Stars = {}
	for _ = 1, 7 do
		local angle = rng:NextNumber(0, math.pi * 2)
		local spot = Vector3.new(math.cos(angle), 0, math.sin(angle)) * rng:NextNumber(0.5, 2.4) + Vector3.new(0, rng:NextNumber(0.4, 3), 0)
		table.insert(self.Stars, { Sprite = spriteElement(folder, root, TEX.Star), Offset = spot, At = rng:NextNumber(0.85, 1.45), Size = rng:NextNumber(0.35, 0.7) })
	end

	folder.Parent = opts.parent or workspace
	self:Render(0)
	return self
end

function IceSlam:Render(t: number)
	local tm = IceSlam.Timing
	local shape = IceSlam.Shape
	local o = self.Origin
	local hit = tm.Hit

	local pre = k(t, 0, hit - 0.03)
	setRing(self.PreRing, o, lerp(shape.PreRing, 0.12, pre ^ 3), lerp(0.05, 0.09, pre), if t < hit - 0.02 then lerp(0.55, 0.05, k(t, 0.15, 0.43)) + 0.5 * k(t, 0.45, hit - 0.02) else 1)
	setSprite(self.Orb, Vector3.new(0, 0.3, 0), 2 * bump(t, 0.3, 0.43, hit), 1 - 0.9 * bump(t, 0.3, 0.43, hit + 0.02), C.White)

	local ringAge = k(t, hit, hit + 0.35)
	setRing(self.ImpactRing, o, lerp(shape.ImpactRing[1], shape.ImpactRing[2], 1 - (1 - ringAge) ^ 2), lerp(0.35, 0.03, ringAge ^ 0.5), if t < hit then 1 else lerp(0, 0.25, k(t, hit, hit + 0.12)) + 0.75 * k(t, hit + 0.12, hit + 0.3))

	local bloom = bump(t, hit - 0.06, hit, hit + 0.18)
	setSprite(self.Bloom, Vector3.new(0, 0.6, 0), 3.2 * bloom, 1 - 0.9 * bloom, C.Glow)
	local haze = bump(t, hit - 0.04, hit, tm.Cool + 0.1)
	setSprite(self.Haze, Vector3.new(0, 1.2, 0), 11 * haze, 1 - 0.8 * haze, C.Glow)
	local flash = bump(t, tm.Shatter - 0.02, tm.Shatter + 0.04, tm.Shatter + 0.25)
	setSprite(self.Flash, Vector3.new(0, 0.6, 0), 5 * flash, 1 - 0.8 * flash, C.White)

	local frostIn = k(t, hit + 0.03, hit + 0.15)
	local frostBright = bump(t, tm.Shatter - 0.05, tm.Shatter + 0.1, tm.Shatter + 0.5)
	local frostOut = k(t, tm.Shatter + 0.3, tm.FrostEnd)
	local frostT = if frostIn <= 0 then 1 else clamp01(lerp(1, 0.45, frostIn) - 0.5 * frostBright + 0.55 * frostOut)
	setImage(self.Crack, o, shape.Frost * outCubic(frostIn), clamp01(frostT + 0.4), C.Frost, 0.6)
	setImage(self.Snow, o, shape.Frost * 0.8 * outCubic(frostIn), frostT, C.White, 1.9)

	local heat = 1 - k(t, hit + 0.03, tm.Cool)
	for _, spike in self.Spikes do
		local grow = if t < hit + spike.Delay then 0 else outBack(k(t, hit + spike.Delay, hit + spike.Delay + tm.Grow))
		local broken = t >= spike.Break + 0.05
		local whiteFlash = t >= spike.Break and not broken
		for _, p in spike.Parts do
			local inst = p.Instance
			if grow <= 0.001 or broken then
				inst.Transparency = 1
			else
				inst.Transparency = 0
				inst.Size = p.Size * grow
				inst.CFrame = CFrame.new(o) * spike.Pose * CFrame.new(p.Rel.Position * grow) * p.Rel.Rotation
				local base = if p.Tone == "A" then C.Ice elseif p.Tone == "B" then C.IceLight else C.Core
				if spike.Center then
					base = base:Lerp(C.Core, 0.55)
				end
				inst.Color = if whiteFlash then C.White else base:Lerp(C.White, heat * 0.7)
			end
		end
	end

	local g = tm.ShardGravity
	local groundY = o.Y
	for _, s in self.Shards do
		local age = t - s.Born
		local inst = s.Instance
		if age < 0 then
			inst.Transparency = 1
		else
			local v = s.Velocity
			local start = o + s.Start
			local landAge = (v.Y + math.sqrt(math.max(v.Y * v.Y + 2 * g * (start.Y - groundY - s.Half), 0))) / g
			local a = math.min(age, landAge)
			local pos = start + v * a + Vector3.new(0, -0.5 * g * a * a, 0)
			local spin = if age < landAge then s.Spin * a else s.Spin * landAge
			inst.CFrame = CFrame.new(pos) * CFrame.Angles(spin.X, spin.Y, spin.Z)
			inst.Transparency = k(t, tm.FrostEnd - 0.5, tm.FrostEnd)
		end
	end

	for _, d in self.Debris do
		if t < d.At then
			d.Instance.Transparency = 1
		else
			d.Instance.CFrame = CFrame.new(o) * d.Offset
			d.Instance.Transparency = k(t, tm.Shatter + 0.5, tm.FrostEnd)
		end
	end

	for _, star in self.Stars do
		local b = bump(t, star.At - 0.06, star.At, star.At + 0.12)
		setSprite(star.Sprite, star.Offset, star.Size * b, 1 - b, C.White, 45 * b)
	end
end

function IceSlam:Destroy()
	self.Folder:Destroy()
end

function IceSlam.Play(origin: Vector3, opts)
	opts = opts or {}
	local effect = IceSlam.new(origin, opts)
	local speed = opts.speed or 1
	local t = 0
	local connection
	connection = RunService.Heartbeat:Connect(function(dt)
		t += dt * speed
		if t >= IceSlam.Timing.Length then
			connection:Disconnect()
			effect:Destroy()
			return
		end
		effect:Render(t)
	end)
	return effect
end

return IceSlam
```
