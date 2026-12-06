---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-build-fx/kit/Assembler/Styles.luau"
lines: 126
---
> Код из `rstudio-skills/roblox-build-fx/kit/Assembler/Styles.luau` (2026-12-06, 62ff3a5, 126 строк). Карточка: [[roblox-build-fx]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	Build styles. Each style = { Order?, Spread?, Setup(record, info, index, count) }.
	Setup sets on the record:
	  From       CFrame the piece starts at           (required)
	  FromScale  starting size multiplier (default 1)
	  Mid        optional middle CFrame (two-leg path: From -> Mid -> final), MidShare = time share of leg 1
	  Time       seconds of flight
	  Ease / Direction   Enum.EasingStyle / Enum.EasingDirection of the (last) leg
	  Flash      true = appears neon white and fades to its real colour
	record.CFrame / record.Size = final state; info = { Min, Max, Center, Height, Radius, Side }.
]]
local Easing = Enum.EasingStyle
local Dir = Enum.EasingDirection

local TAU = math.pi * 2
local UP = Vector3.yAxis

local function randomAngles()
	return CFrame.Angles(math.random() * TAU, math.random() * TAU, math.random() * TAU)
end

local Styles = {}

-- Pieces burst out of the centre, hang scattered around, then snap into place.
Styles.Lego = {
	Order = "Random",
	Spread = 0.4,
	Setup = function(r, info)
		local final = r.CFrame
		local radius = math.max(info.Radius, 4) * 1.2
		local offset = Vector3.new((math.random() - 0.5) * 2 * radius, 3 + math.random() * (info.Height + 4), (math.random() - 0.5) * 2 * radius)
		r.From = CFrame.new(info.Center)
		r.FromScale = 0.12
		r.Mid = CFrame.new(final.Position + offset) * randomAngles()
		r.MidShare = 0.6
		r.Time = 1.4
		r.Ease = Easing.Quint
		r.Direction = Dir.Out
	end,
}

-- Pieces fall from the sky bottom-up and bounce on landing.
Styles.Drop = {
	Order = "Bottom",
	Spread = 1.3,
	Setup = function(r, info)
		r.From = r.CFrame + UP * (info.Height + 18)
		r.Time = 0.6
		r.Ease = Easing.Bounce
		r.Direction = Dir.Out
	end,
}

-- Pieces rise out of the ground with a small overshoot.
Styles.Rise = {
	Order = "Bottom",
	Spread = 1.1,
	Setup = function(r, info)
		r.From = r.CFrame - UP * (info.Height + 4)
		r.Time = 0.7
		r.Ease = Easing.Back
		r.Direction = Dir.Out
	end,
}

-- Pieces grow from nothing in place, springy.
Styles.Pop = {
	Order = "Bottom",
	Spread = 1.2,
	Setup = function(r)
		r.From = r.CFrame
		r.FromScale = 0
		r.Time = 0.45
		r.Ease = Easing.Back
		r.Direction = Dir.Out
	end,
}

-- Pieces blink in at random, glowing white, then cool down to their colour.
Styles.Flash = {
	Order = "Random",
	Spread = 1.4,
	Setup = function(r)
		r.From = r.CFrame
		r.FromScale = 1.25
		r.Time = 0.25
		r.Ease = Easing.Quad
		r.Direction = Dir.Out
		r.Flash = true
	end,
}

-- Pieces swirl in from a ring around the build.
Styles.Spiral = {
	Order = "Bottom",
	Spread = 1.4,
	Setup = function(r, info, index, count)
		local final = r.CFrame
		local angle = index / count * TAU * 3
		local radius = math.max(info.Radius, 4) + 10
		local ring = Vector3.new(math.cos(angle) * radius, info.Height * 0.5 + 6, math.sin(angle) * radius)
		r.From = CFrame.new(info.Center + ring) * randomAngles()
		r.FromScale = 0.3
		r.Mid = CFrame.new(final.Position + UP * 4) * CFrame.Angles(0, math.pi, 0) * final.Rotation
		r.MidShare = 0.65
		r.Time = 1.1
		r.Ease = Easing.Back
		r.Direction = Dir.Out
		r.Flash = true
	end,
}

-- Pieces slide in from one side, one column after another.
Styles.Slide = {
	Order = "Side",
	Spread = 1.2,
	Setup = function(r, info)
		r.From = r.CFrame - info.Side * (info.Radius * 2 + 14) + UP * 2
		r.Time = 0.55
		r.Ease = Easing.Back
		r.Direction = Dir.Out
	end,
}

return Styles
```
