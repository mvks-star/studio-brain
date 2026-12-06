---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-build-fx/kit/Assembler/init.luau"
lines: 292
---
> Код из `rstudio-skills/roblox-build-fx/kit/Assembler/init.luau` (2026-12-06, 62ff3a5, 292 строк). Карточка: [[roblox-build-fx]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	Assembler — animated "build from pieces" for any Model / Folder / BasePart.

	  Assembler.Build(target, options?) -> handle
	      options = {
	          Style  = "Lego" | "Drop" | "Rise" | "Pop" | "Flash" | "Spiral" | "Slide"  (default "Lego")
	          Order  = "Bottom" | "Top" | "Random" | "Center" | "Side"  (stagger order, default per style)
	          Speed  = 1            -- >1 faster, <1 slower
	          Spread = 1.2          -- total stagger time in seconds (all parts start within it)
	          Finish = { "Shake", "Pulse", "Flash", "Puff" }  -- effects after the last piece lands
	          OnDone = function(target) end
	      }
	      handle:Cancel()          -- snap to final state right now
	      handle.Done              -- true when finished

	  Assembler.Hide(target)       -- hide until Build (Build hides by itself too)
	  Assembler.Styles / Assembler.Finish  -- add your own styles / finishers (see child modules)

	Every part is restored exactly (CFrame, Size, Anchored, CanCollide, Transparency, Color, Material).
	One Heartbeat connection drives every running build; moves go through workspace:BulkMoveTo.
	Run it on the CLIENT for smooth motion (the server would replicate every frame).
]]
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Styles = require(script.Styles)
local Finish = require(script.Finish)

local Assembler = {}
Assembler.Styles = Styles
Assembler.Finish = Finish

local WHITE = Color3.new(1, 1, 1)
local FLASH_TIME = 0.35

local active = {}
local connection

local function ease(alpha, style, direction)
	return TweenService:GetValue(alpha, style or Enum.EasingStyle.Quad, direction or Enum.EasingDirection.Out)
end

local function collect(target)
	local parts, extras = {}, {}
	local list = target:IsA("BasePart") and { target } or {}
	for _, d in ipairs(target:GetDescendants()) do
		table.insert(list, d)
	end
	for _, d in ipairs(list) do
		if d:IsA("BasePart") then
			table.insert(parts, d)
		elseif d:IsA("Decal") or d:IsA("Texture") then
			table.insert(extras, { d, "Transparency", d.Transparency, 1 })
		elseif d:IsA("BillboardGui") or d:IsA("SurfaceGui") or d:IsA("Light")
			or d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") then
			table.insert(extras, { d, "Enabled", d.Enabled, false })
		end
	end
	return parts, extras
end

local function bounds(records)
	local min, max = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, r in ipairs(records) do
		local half = r.Size / 2
		min = min:Min(r.CFrame.Position - half)
		max = max:Max(r.CFrame.Position + half)
	end
	return min, max
end

local function orderKey(order, record, info)
	local p = record.CFrame.Position
	if order == "Top" then
		return -p.Y
	elseif order == "Random" then
		return math.random()
	elseif order == "Center" then
		return (p - info.Center).Magnitude
	elseif order == "Side" then
		return p:Dot(info.Side)
	end
	return p.Y -- Bottom
end

local function restore(record)
	local part = record.Part
	part.Size = record.Size
	part.CFrame = record.CFrame
	part.Anchored = record.Anchored
	part.CanCollide = record.CanCollide
	part.Transparency = record.Transparency
	part.Color = record.Color
	part.Material = record.Material
end

local function reveal(record)
	local part = record.Part
	part.Transparency = record.Transparency
	if record.Flash then
		part.Material = Enum.Material.Neon
		part.Color = WHITE
	end
end

local function finishBuild(build)
	build.Done = true
	active[build] = nil
	for _, record in ipairs(build.Records) do
		restore(record)
	end
	for _, extra in ipairs(build.Extras) do
		extra[1][extra[2]] = extra[3]
	end
	local finishers = build.Options.Finish or {}
	for _, name in ipairs(finishers) do
		local fn = Finish[name]
		if fn then
			task.spawn(fn, build.Records, build.Info)
		end
	end
	if build.Options.OnDone then
		task.spawn(build.Options.OnDone, build.Target)
	end
end

local function step()
	local now = os.clock()
	local parts, cframes = {}, {}
	for build in pairs(active) do
		local elapsed = (now - build.Start) * build.Speed
		local running = false
		for _, r in ipairs(build.Records) do
			if r.Landed then
				continue
			end
			running = true
			local t = elapsed - r.Delay
			if t < 0 then
				continue
			end
			if not r.Shown then
				r.Shown = true
				reveal(r)
			end
			local alpha = math.min(t / r.Time, 1)
			local cf, scale
			if r.Mid then
				-- two legs: From -> Mid (first MidShare of the time), Mid -> final
				local share = r.MidShare or 0.55
				if alpha < share then
					local a = ease(alpha / share, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
					cf = r.From:Lerp(r.Mid, a)
					scale = r.FromScale + (1 - r.FromScale) * a
				else
					local a = ease((alpha - share) / (1 - share), r.Ease, r.Direction)
					cf = r.Mid:Lerp(r.CFrame, a)
					scale = 1
				end
			else
				local a = ease(alpha, r.Ease, r.Direction)
				cf = r.From:Lerp(r.CFrame, a)
				scale = r.FromScale + (1 - r.FromScale) * a
			end
			if r.FromScale ~= 1 then
				r.Part.Size = r.Size * math.max(scale, 0.01)
			end
			if r.Flash then
				local f = math.min(t / (FLASH_TIME + r.Time), 1)
				r.Part.Color = WHITE:Lerp(r.Color, f)
				if f >= 1 then
					r.Part.Material = r.Material
				end
			end
			table.insert(parts, r.Part)
			table.insert(cframes, cf)
			if alpha >= 1 and (not r.Flash or t >= FLASH_TIME + r.Time) then
				r.Landed = true
			end
		end
		if not running then
			finishBuild(build)
		end
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
	end
	if next(active) == nil and connection then
		connection:Disconnect()
		connection = nil
	end
end

function Assembler.Hide(target: Instance)
	local parts, extras = collect(target)
	for _, part in ipairs(parts) do
		if part:GetAttribute("_AsmT") == nil then
			part:SetAttribute("_AsmT", part.Transparency)
			part:SetAttribute("_AsmC", part.CanCollide)
		end
		part.Transparency = 1
		part.CanCollide = false
	end
	for _, extra in ipairs(extras) do
		extra[1][extra[2]] = extra[4]
	end
end

function Assembler.Build(target: Instance, options: { [string]: any }?)
	options = options or {}
	local style = Styles[options.Style or "Lego"] or Styles.Lego
	local parts, extras = collect(target)

	-- original state (Hide() may already have stored transparency / collision)
	local records = {}
	for _, part in ipairs(parts) do
		table.insert(records, {
			Part = part,
			CFrame = part.CFrame,
			Size = part.Size,
			Anchored = part.Anchored,
			CanCollide = part:GetAttribute("_AsmC") ~= nil and part:GetAttribute("_AsmC") or part.CanCollide,
			Transparency = part:GetAttribute("_AsmT") or part.Transparency,
			Color = part.Color,
			Material = part.Material,
		})
		part:SetAttribute("_AsmT", nil)
		part:SetAttribute("_AsmC", nil)
	end

	local min, max = bounds(records)
	local info = {
		Min = min,
		Max = max,
		Center = (min + max) / 2,
		Height = max.Y - min.Y,
		Radius = math.max(max.X - min.X, max.Z - min.Z) / 2,
		Side = options.SideVector or Vector3.xAxis,
	}

	-- stagger
	local order = options.Order or style.Order or "Bottom"
	local sorted = table.clone(records)
	local keys = {}
	for _, r in ipairs(records) do
		keys[r] = orderKey(order, r, info)
	end
	table.sort(sorted, function(a, b)
		return keys[a] < keys[b]
	end)
	local spread = options.Spread or style.Spread or 1.2
	for i, r in ipairs(sorted) do
		r.Delay = #sorted > 1 and (i - 1) / (#sorted - 1) * spread or 0
		r.FromScale = 1
		style.Setup(r, info, i, #sorted)
	end

	-- hide everything; parts appear when their delay passes
	for _, r in ipairs(records) do
		r.Part.Anchored = true
		r.Part.CanCollide = false
		r.Part.Transparency = 1
	end
	for _, extra in ipairs(extras) do
		extra[1][extra[2]] = extra[4]
	end

	local build = {
		Target = target,
		Records = records,
		Extras = extras,
		Info = info,
		Options = options,
		Speed = options.Speed or 1,
		Start = os.clock(),
		Done = false,
	}
	function build.Cancel()
		if not build.Done then
			finishBuild(build)
		end
	end

	active[build] = true
	if not connection then
		connection = RunService.Heartbeat:Connect(step)
	end
	return build
end

return Assembler
```
