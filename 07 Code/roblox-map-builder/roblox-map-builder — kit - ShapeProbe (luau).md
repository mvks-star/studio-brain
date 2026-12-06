---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-map-builder/kit/ShapeProbe.luau"
lines: 155
---
> Код из `rstudio-skills/roblox-map-builder/kit/ShapeProbe.luau` (2026-12-06, 62ff3a5, 155 строк). Карточка: [[roblox-map-builder]] · Репозиторий: [[rstudio-skills]]

```lua
-- ShapeProbe: measure the geometry of any MeshPart with raycasts, in the mesh's LOCAL axes,
-- and guess a shape family. Used to catalogue mesh packs whose parts are all called "MeshPart"
-- (EditableMesh can't read meshes uploaded by someone else: "no permission to load asset").
--
-- Paste into MCP execute_luau (Edit datamodel). It defines _G.ShapeProbe / _G.ShapeClassify.
-- Raycasts hit COLLISION geometry (CollisionFidelity Default = convex decomposition): good for
-- outlines, holes, slopes and taper; not for tiny details. Always confirm with a screenshot.
--
-- Descriptor fields (all in local axes, part normalised to its bounding box):
--   fillTop      share of a 9x9 top-down grid that hits (square 1.0, circle ~0.78, triangle ~0.5)
--   ratioXZ/peaksXZ  radial outline seen from the top: min/max radius and number of corners
--                    (square 4/0.71, hexagon 6/0.8, octagon 8/0.92, circle ~1.0, 5-star 5/<0.6)
--   ratioXY/peaksXY  same, seen from the front (-Z)
--   holeY/Z/X    a ray through the centre along that axis misses (ring, tube, frame)
--   slopeX/Z     linear fit of top height vs x/z: |slope| > 0.6 = ramp/wedge; sign = rising side
--   centerTop/edgeTop  top height in the centre vs the border (peaks: pyramid, cone, dome)
--   wTop/wBot    width along X at y = +0.35 / -0.35 of the height (taper: frustum, pyramid, bell)
--                0.00/1.00 with a big slope = ramp; equal values = prism
--
-- Ramp shape: sample the top height along Z at x = 0 (9 points) and compare with the straight
-- line between the ends: mean deviation ~0 straight, > +0.1 convex (rounded), < -0.1 concave
-- (quarter-pipe). See SHAPES lab notes in ../reference/identify-shapes.md.

local function probe(part: BasePart)
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { part }
	local cf, s = part.CFrame, part.Size
	local function ray(localOrigin: Vector3, localDir: Vector3)
		local r = workspace:Raycast(cf:PointToWorldSpace(localOrigin), cf:VectorToWorldSpace(localDir), rp)
		return r and cf:PointToObjectSpace(r.Position) or nil
	end
	local N = 9
	local top = {}
	local hitsTop, hitsBot = 0, 0
	for i = 1, N do
		for j = 1, N do
			local x = ((i - 0.5) / N - 0.5) * s.X * 0.98
			local z = ((j - 0.5) / N - 0.5) * s.Z * 0.98
			local h = ray(Vector3.new(x, s.Y, z), Vector3.new(0, -s.Y * 2, 0))
			local b = ray(Vector3.new(x, -s.Y, z), Vector3.new(0, s.Y * 2, 0))
			top[(i - 1) * N + j] = h and (h.Y / s.Y + 0.5) or false
			if h then hitsTop += 1 end
			if b then hitsBot += 1 end
		end
	end
	local sx, sz, n, sh, mx, mz = 0, 0, 0, 0, 0, 0
	for i = 1, N do
		for j = 1, N do
			local h = top[(i - 1) * N + j]
			if h then
				local x, z = (i - 0.5) / N - 0.5, (j - 0.5) / N - 0.5
				sx += x * h; sz += z * h; sh += h; n += 1; mx += x * x; mz += z * z
			end
		end
	end
	local c = math.ceil(N / 2)
	local edge, edgeN = 0, 0
	for i = 1, N do
		for j = 1, N do
			if i == 1 or j == 1 or i == N or j == N then
				local h = top[(i - 1) * N + j]
				if h then edge += h; edgeN += 1 end
			end
		end
	end
	local function radial(plane: string, count: number)
		local rs = {}
		local R = math.max(s.X, s.Y, s.Z) * 1.5
		for k = 0, count - 1 do
			local a = k / count * 2 * math.pi
			local dir = plane == "XZ" and Vector3.new(math.cos(a), 0, math.sin(a)) or Vector3.new(math.cos(a), math.sin(a), 0)
			local h = ray(dir * R, -dir * R)
			rs[k + 1] = h and Vector3.new(h.X / s.X, plane == "XZ" and 0 or h.Y / s.Y, plane == "XZ" and h.Z / s.Z or 0).Magnitude or 0
		end
		local mn, mxr, peaks = 9, 0, 0
		for k = 1, count do mn = math.min(mn, rs[k]); mxr = math.max(mxr, rs[k]) end
		for k = 1, count do
			local p, q = rs[(k - 2) % count + 1], rs[k % count + 1]
			if rs[k] > p and rs[k] >= q and rs[k] > mn + (mxr - mn) * 0.35 then peaks += 1 end
		end
		return mn / math.max(mxr, 1e-6), peaks
	end
	local ratioXZ, peaksXZ = radial("XZ", 72)
	local ratioXY, peaksXY = radial("XY", 72)
	local function hole(axis: string)
		local d = axis == "Y" and Vector3.new(0, 1, 0) or axis == "Z" and Vector3.new(0, 0, 1) or Vector3.new(1, 0, 0)
		local len = axis == "Y" and s.Y or axis == "Z" and s.Z or s.X
		return ray(-d * len, d * len * 2) == nil
	end
	local function width(yf: number)
		local y = yf * s.Y
		local a = ray(Vector3.new(s.X, y, 0), Vector3.new(-s.X * 2, 0, 0))
		local b = ray(Vector3.new(-s.X, y, 0), Vector3.new(s.X * 2, 0, 0))
		if not (a and b) then return 0 end
		return (a.X - b.X) / s.X
	end
	local mxd = math.max(s.X, s.Y, s.Z)
	return {
		dims = string.format("%.2f,%.2f,%.2f", s.X / mxd, s.Y / mxd, s.Z / mxd),
		fillTop = hitsTop / (N * N), fillBot = hitsBot / (N * N),
		slopeX = n > 0 and sx / math.max(mx, 1e-6) or 0, slopeZ = n > 0 and sz / math.max(mz, 1e-6) or 0,
		centerTop = top[(c - 1) * N + c] or -1, edgeTop = edgeN > 0 and edge / edgeN or 0,
		ratioXZ = ratioXZ, peaksXZ = peaksXZ, ratioXY = ratioXY, peaksXY = peaksXY,
		holeY = hole("Y"), holeZ = hole("Z"), holeX = hole("X"),
		wTop = width(0.35), wBot = width(-0.35),
	}
end

local function outline(ratio: number, peaks: number): string
	if ratio > 0.93 then return "round" end
	if peaks == 3 then return "triangle" end
	if peaks == 4 then return ratio < 0.74 and "square" or (ratio < 0.8 and "square·small-bevel" or "square·big-bevel") end
	if peaks == 5 then return ratio < 0.6 and "5-star" or "pentagon" end
	if peaks == 6 then return ratio < 0.72 and "6-star" or "hexagon" end
	if peaks == 8 then return ratio < 0.6 and "8-star" or (ratio > 0.9 and "octagon" or "square·chamfered") end
	if peaks >= 5 and ratio < 0.65 then return peaks .. "-star" end
	if peaks >= 10 then return "round-ish" end
	return peaks .. "-gon"
end

-- First guess of a name. Check it on a screenshot; prefer the measurements over your eyes for
-- slope/taper (a frustum seen at an angle looks like a ramp; a ramp seen from its tall side looks like a cube).
local function classify(d): string
	local dims = string.split(d.dims, ",")
	local X, Y, Z = tonumber(dims[1]) :: number, tonumber(dims[2]) :: number, tonumber(dims[3]) :: number
	local oXZ, oXY = outline(d.ratioXZ, d.peaksXZ), outline(d.ratioXY, d.peaksXY)
	local taper = (d.wBot > 0.05) and d.wTop / d.wBot or 1
	if d.holeY or d.holeZ or d.holeX then
		local axis = d.holeY and "Y" or d.holeZ and "Z" or "X"
		local thick = axis == "Y" and Y or axis == "Z" and Z or X
		return (thick < 0.45 and "Ring" or "Tube") .. " (" .. (axis == "Y" and oXZ or oXY) .. ", hole along " .. axis .. ")"
	end
	if d.wTop < 0.05 and d.wBot > 0.8 and math.max(math.abs(d.slopeX), math.abs(d.slopeZ)) > 0.6 then
		local dir = math.abs(d.slopeZ) >= math.abs(d.slopeX) and (d.slopeZ > 0 and "+Z" or "-Z") or (d.slopeX > 0 and "+X" or "-X")
		return "Ramp (rises to " .. dir .. ")"
	end
	if oXZ == "round" and oXY == "round" then
		if taper < 0.85 then return "Dome / half-sphere" end
		return (math.abs(X - Y) < 0.1 and math.abs(Y - Z) < 0.1) and "Sphere" or "Ellipsoid"
	end
	local peak = d.centerTop - d.edgeTop
	if peak > 0.35 and taper < 0.35 then return oXZ == "round" and "Cone" or ("Pyramid (" .. oXZ .. " base)") end
	if taper < 0.88 then return "Frustum (" .. oXZ .. " base, top " .. math.floor(taper * 100 + 0.5) .. "%)" end
	if oXZ == "round" then return "Cylinder" end
	if string.find(oXZ, "star") then return "Star prism (" .. oXZ .. ")" end
	if oXZ == "triangle" then return "Triangle prism" end
	if string.find(oXZ, "square") then return "Box (top " .. oXZ .. ", front " .. oXY .. ")" end
	return "Prism (" .. oXZ .. ")"
end

_G.ShapeProbe = probe
_G.ShapeClassify = classify
return { probe = probe, classify = classify }
```
