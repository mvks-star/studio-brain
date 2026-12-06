---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-map-builder/kit/ShapeKit.luau"
lines: 300
---
> Код из `rstudio-skills/roblox-map-builder/kit/ShapeKit.luau` (2026-12-06, 62ff3a5, 300 строк). Карточка: [[roblox-map-builder]] · Репозиторий: [[rstudio-skills]]

```lua
--!strict
-- ShapeKit: edit-time map builder for Roblox Studio (used from MCP execute_luau / the command bar).
-- Install as ServerStorage.ShapeLibrary.ShapeKit, next to the catalogued meshes:
--   ServerStorage.ShapeLibrary/<Family>/<KEY name>   (MeshParts with attributes ShapeKey, ShapeName,
--   Family, Shading, SourcePack, HoleAxis, TopOutline, FrontOutline, TopSlopeXZ, TaperTopBottom)
-- Never required at runtime by the game. Everything it creates is plain anchored parts.
--
--   local K = require(game.ServerStorage.ShapeLibrary.ShapeKit)
--   K.find("door slab")                        -> { MeshPart templates }
--   K.mesh("SQ348", { Size = Vector3.new(14, 20, 3), CFrame = cf, Color = c, Parent = folder })
--   K.part({ Size = ..., CFrame = ..., Color = ..., Material = ..., Parent = ... })
--   K.zone(parent, "Zone", size, cf, "PortalZone", { PortalId = "Solo" })
--   K.wall(parent, "InvisibleWall_N", size, cf)
--   K.label(part, Enum.NormalId.Front, { { Name = "Title", Text = "SHOP", Y = 0.05, H = 0.6 } })
--   K.groundY(x, z)                             -> terrain surface height (raycast, terrain only)
--   Round zones (cf = bottom centre):
--   K.tube(parent, "Rim", cf, 7.2, 6.4, 1.4, { Color = c, Material = Enum.Material.Neon })   -> CSG neon ring
--   K.cylZone(parent, "Hitbox", cf, 8.5, 8, "TeleportZone", { TeleportId = 1 })            -> round trigger
--   K.wallTube(parent, cf, 6.4, 7.2, 24)        -> invisible ring wall hugging the tube (no way in or out)
--   K.glowWall(parent, cf, 6.8, 7, 32, color, 0.45)  -> gradient light curtain of beams

local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")

local K = {}

local LIB = ServerStorage:WaitForChild("ShapeLibrary")
local DEFAULT_FONT = Enum.Font.FredokaOne

-- ── library lookup ───────────────────────────────────────────────────────────

local byKey: { [string]: MeshPart } = {}
local all: { MeshPart } = {}

local function index()
	table.clear(byKey); table.clear(all)
	for _, d in ipairs(LIB:GetDescendants()) do
		if d:IsA("MeshPart") then
			local key = d:GetAttribute("ShapeKey")
			if key then byKey[key] = d; table.insert(all, d) end
		end
	end
	table.sort(all, function(a, b) return (a:GetAttribute("ShapeKey") :: string) < (b:GetAttribute("ShapeKey") :: string) end)
end
index()
K.reindex = index

-- Every word of the query must appear in "KEY name family shading" (case-insensitive).
-- "smooth" / "flat" are matched against the Shading attribute too.
function K.find(query: string): { MeshPart }
	local words = string.split(string.lower(query), " ")
	local out = {}
	for _, m in ipairs(all) do
		local hay = string.lower(string.format("%s %s %s %s", m:GetAttribute("ShapeKey"), m:GetAttribute("ShapeName"),
			m:GetAttribute("Family"), m:GetAttribute("Shading")))
		local ok = true
		for _, w in ipairs(words) do
			if w ~= "" and not string.find(hay, w, 1, true) then ok = false; break end
		end
		if ok then table.insert(out, m) end
	end
	return out
end

-- Key ("SQ348") or a query; the first match wins.
function K.get(keyOrQuery: string): MeshPart
	local m = byKey[keyOrQuery] or K.find(keyOrQuery)[1]
	assert(m, "ShapeKit: no shape for '" .. keyOrQuery .. "'")
	return m
end

-- One-line description for logs / planning.
function K.describe(keyOrQuery: string): string
	local m = K.get(keyOrQuery)
	return string.format("%s  %s  [%s, %s]  mesh %s  hole=%s top=%s front=%s slope=%s taper=%s",
		m:GetAttribute("ShapeKey"), m:GetAttribute("ShapeName"), m:GetAttribute("Family"), m:GetAttribute("Shading"),
		tostring(m.Size), m:GetAttribute("HoleAxis") or "", m:GetAttribute("TopOutline") or "", m:GetAttribute("FrontOutline") or "",
		m:GetAttribute("TopSlopeXZ") or "", m:GetAttribute("TaperTopBottom") or "")
end

-- ── builders ────────────────────────────────────────────────────────────────

type Props = { [string]: any }

local function apply(inst: Instance, props: Props, skip: { [string]: boolean })
	-- Size before CFrame (keeps the centre where you asked), Parent last.
	if props.Size then (inst :: any).Size = props.Size end
	if props.CFrame then (inst :: any).CFrame = props.CFrame end
	for k, v in pairs(props) do
		if k ~= "Size" and k ~= "CFrame" and k ~= "Parent" and k ~= "Tags" and k ~= "Attributes" and not skip[k] then
			(inst :: any)[k] = v
		end
	end
	if props.Tags then for _, t in ipairs(props.Tags) do CollectionService:AddTag(inst, t) end end
	if props.Attributes then for k, v in pairs(props.Attributes) do inst:SetAttribute(k, v) end end
	if props.Parent then inst.Parent = props.Parent end
end

-- Clone a catalogued mesh. Size is the bounding box you want (the mesh stretches to fill it).
-- The mesh's own axes are the catalogue's axes ("rises to +Z" etc.); rotate with CFrame.
function K.mesh(keyOrQuery: string, props: Props): MeshPart
	local m = K.get(keyOrQuery):Clone()
	for _, a in ipairs({ "SourcePack", "SourceName", "HoleAxis", "TopOutline", "FrontOutline", "TopSlopeXZ", "TaperTopBottom" }) do
		m:SetAttribute(a, nil)
	end
	m.Anchored = true
	m.Name = props.Name or (m:GetAttribute("ShapeName") :: string)
	apply(m, props, { Name = true })
	return m
end

-- Plain part. Shape = Enum.PartType.Cylinder makes the round axis X: use K.disc for flat discs.
function K.part(props: Props): BasePart
	local p = Instance.new(props.Class or "Part") :: BasePart
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	if props.Shape then (p :: any).Shape = props.Shape end
	apply(p, props, { Class = true, Shape = true })
	return p
end

-- Flat cylinder lying on the ground: diameter d, thickness t, centre at cf (cf's Y = centre height).
function K.disc(d: number, t: number, cf: CFrame, props: Props): BasePart
	props.Shape = Enum.PartType.Cylinder
	props.Size = Vector3.new(t, d, d)
	props.CFrame = cf * CFrame.Angles(0, 0, math.rad(90))
	return K.part(props)
end

-- Invisible trigger volume. Never collides, never blocks the camera or raycasts.
function K.zone(parent: Instance, name: string, size: Vector3, cf: CFrame, tag: string?, attrs: { [string]: any }?): BasePart
	return K.part({ Name = name, Size = size, CFrame = cf, Parent = parent, Transparency = 1, CanCollide = false,
		CanTouch = true, CanQuery = false, CastShadow = false, Tags = tag and { tag } or nil, Attributes = attrs })
end

-- Invisible wall: collides with players, ignored by camera raycasts and touch events.
function K.wall(parent: Instance, name: string, size: Vector3, cf: CFrame): BasePart
	return K.part({ Name = name, Size = size, CFrame = cf, Parent = parent, Transparency = 1, CanCollide = true,
		CanTouch = false, CanQuery = false, CastShadow = false, Tags = { "InvisibleWall" } })
end

-- Ring of invisible walls (circle of radius r around centre c), plus an optional ceiling.
function K.wallRing(parent: Instance, c: Vector3, r: number, height: number, segments: number?, ceiling: boolean?)
	local n = segments or 36
	local seg = 2 * r * math.tan(math.pi / n) + 1
	for i = 1, n do
		local a = (i - 0.5) * 2 * math.pi / n
		local pos = c + Vector3.new(math.sin(a) * (r + 2), height / 2, math.cos(a) * (r + 2))
		K.wall(parent, string.format("InvisibleWall_%02d", i), Vector3.new(seg, height, 4), CFrame.lookAt(pos, Vector3.new(c.X, pos.Y, c.Z)))
	end
	if ceiling then
		K.wall(parent, "InvisibleCeiling", Vector3.new(r * 2 + 12, 4, r * 2 + 12), CFrame.new(c + Vector3.new(0, height + 2, 0)))
	end
end

-- Rectangle of invisible walls around centre c (half sizes hx, hz).
function K.wallBox(parent: Instance, c: Vector3, hx: number, hz: number, height: number, ceiling: boolean?)
	local t = 4
	K.wall(parent, "InvisibleWall_North", Vector3.new(hx * 2 + t * 2, height, t), CFrame.new(c + Vector3.new(0, height / 2, -hz - t / 2)))
	K.wall(parent, "InvisibleWall_South", Vector3.new(hx * 2 + t * 2, height, t), CFrame.new(c + Vector3.new(0, height / 2, hz + t / 2)))
	K.wall(parent, "InvisibleWall_West", Vector3.new(t, height, hz * 2), CFrame.new(c + Vector3.new(-hx - t / 2, height / 2, 0)))
	K.wall(parent, "InvisibleWall_East", Vector3.new(t, height, hz * 2), CFrame.new(c + Vector3.new(hx + t / 2, height / 2, 0)))
	if ceiling then K.wall(parent, "InvisibleCeiling", Vector3.new(hx * 2 + 8, t, hz * 2 + 8), CFrame.new(c + Vector3.new(0, height + t / 2, 0))) end
end

-- -- round zones: teleport circles, shop circles (see recipes.md "Round teleport") ---------------------------
-- Every cf below is the centre of the BOTTOM face (ground level), Y up.

local UPRIGHT = CFrame.Angles(0, 0, math.rad(90)) -- Part cylinder: round axis X -> vertical

-- Hollow neon tube by CSG: outer radius ro, inner radius ri, height h. Crisp band at any size
-- (catalogue ring meshes SQ102/SQ103 scale their band width with the ring).
function K.tube(parent: Instance, name: string, cf: CFrame, ro: number, ri: number, h: number, props: Props?): UnionOperation
	local o = Instance.new("Part"); o.Shape = Enum.PartType.Cylinder; o.Anchored = true
	o.Size = Vector3.new(h, ro * 2, ro * 2); o.CFrame = cf * CFrame.new(0, h / 2, 0) * UPRIGHT; o.Parent = workspace
	local i = Instance.new("Part"); i.Shape = Enum.PartType.Cylinder; i.Anchored = true
	i.Size = Vector3.new(h + 1, ri * 2, ri * 2); i.CFrame = o.CFrame; i.Parent = workspace
	local ok, u = pcall(function()
		return o:SubtractAsync({ i }, Enum.CollisionFidelity.PreciseConvexDecomposition, Enum.RenderFidelity.Precise)
	end)
	o:Destroy(); i:Destroy()
	if not ok then error("K.tube: CSG failed: " .. tostring(u)) end
	local union = u :: UnionOperation
	union.Name = name; union.Anchored = true; union.UsePartColor = true
	apply(union, props or {}, {})
	union.Parent = parent
	return union
end

-- Round trigger volume (Shape = Cylinder, axis turned vertical): radius r, height h. Round zones stay round.
function K.cylZone(parent: Instance, name: string, cf: CFrame, r: number, h: number, tag: string?, attrs: { [string]: any }?): BasePart
	return K.part({ Name = name, Shape = Enum.PartType.Cylinder, Size = Vector3.new(h, r * 2, r * 2), CFrame = cf * CFrame.new(0, h / 2, 0) * UPRIGHT,
		Parent = parent, Transparency = 1, CanCollide = false, CanTouch = true, CanQuery = false, CastShadow = false,
		Tags = tag and { tag } or nil, Attributes = attrs })
end

-- Invisible collision ring that hugs a tube (ri..ro): nobody walks in from outside or out from inside.
-- 48 segments are round to ~0.02 studs at r = 7. Height 24 > jump height (7.2).
function K.wallTube(parent: Instance, cf: CFrame, ri: number, ro: number, h: number, segments: number?): Model
	local n = segments or 48
	local m = Instance.new("Model"); m.Name = "InvisibleWalls"; m.Parent = parent
	local rm, seg = (ri + ro) / 2, 2 * ro * math.tan(math.pi / n) + 0.05
	for k = 1, n do
		local a = (k - 0.5) * 2 * math.pi / n
		local pos = cf * (Vector3.new(math.sin(a), 0, math.cos(a)) * rm + Vector3.new(0, h / 2, 0))
		K.wall(m, string.format("Wall_%02d", k), Vector3.new(seg, h, ro - ri), CFrame.lookAt(pos, cf * Vector3.new(0, h / 2, 0)))
	end
	return m
end

-- Glowing gradient wall around a circle: n flat Beams (no texture), t0 transparency at the bottom -> 1 at the top.
-- A FaceCamera = false beam's NORMAL is its attachments' SecondaryAxis (Y): Y = radial, X = tangent.
-- LightEmission 0: additive beams vanish over white snow.
function K.glowWall(parent: Instance, cf: CFrame, r: number, h: number, n: number, color: Color3, t0: number, props: Props?): BasePart
	local holder = K.part({ Name = "GlowWall", Size = Vector3.new(1, 1, 1), CFrame = cf, Transparency = 1, CanCollide = false,
		CanTouch = false, CanQuery = false, CastShadow = false, Parent = parent })
	local w, rm = 2 * r * math.sin(math.pi / n), r * math.cos(math.pi / n) -- chord width, chord midpoints: no overlap
	for k = 1, n do
		local a = (k - 0.5) * 2 * math.pi / n
		local radial = Vector3.new(math.sin(a), 0, math.cos(a))
		local tangent = Vector3.new(radial.Z, 0, -radial.X)
		local a0 = Instance.new("Attachment"); a0.Name = "A" .. k; a0.CFrame = CFrame.fromMatrix(radial * rm, tangent, radial); a0.Parent = holder
		local a1 = Instance.new("Attachment"); a1.Name = "B" .. k; a1.CFrame = CFrame.fromMatrix(radial * rm + Vector3.new(0, h, 0), tangent, radial); a1.Parent = holder
		local b = Instance.new("Beam"); b.Name = "Beam" .. k
		b.Attachment0 = a0; b.Attachment1 = a1; b.Width0 = w; b.Width1 = w; b.FaceCamera = false; b.Segments = 1
		b.Color = ColorSequence.new(color); b.LightEmission = 0; b.LightInfluence = 0
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, t0), NumberSequenceKeypoint.new(0.5, t0 + (1 - t0) * 0.55), NumberSequenceKeypoint.new(1, 1) })
		if props then for kk, v in pairs(props) do (b :: any)[kk] = v end end
		b.Parent = holder
	end
	return holder
end

-- SurfaceGui text on a part face. lines = { {Name, Text, Y, H, Color?, Stroke?, Font?, X?, W?, Align?} } (Y/H/X/W are 0..1)
-- Front = the part's -Z face. Build signs so -Z faces the viewer (CFrame.lookAt(pos, viewer)).
function K.label(part: BasePart, face: Enum.NormalId, lines: { Props }, ppu: number?): SurfaceGui
	local sg = Instance.new("SurfaceGui")
	sg.Name = "Gui"; sg.Face = face; sg.LightInfluence = 0
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; sg.PixelsPerStud = ppu or 40
	for _, l in ipairs(lines) do
		local t = Instance.new("TextLabel")
		t.Name = l.Name or "Text"; t.BackgroundTransparency = 1
		t.Position = UDim2.fromScale(l.X or 0.04, l.Y or 0); t.Size = UDim2.fromScale(l.W or 0.92, l.H or 0.5)
		t.Font = l.Font or DEFAULT_FONT; t.TextScaled = true; t.Text = l.Text or ""
		t.TextColor3 = l.Color or Color3.new(1, 1, 1)
		t.TextXAlignment = l.Align or Enum.TextXAlignment.Center
		local s = Instance.new("UIStroke"); s.Thickness = l.StrokeThickness or 3; s.Color = l.Stroke or Color3.fromRGB(30, 30, 50); s.Parent = t
		t.Parent = sg
	end
	sg.Parent = part
	return sg
end

-- ── placement helpers ───────────────────────────────────────────────────────

local terrainOnly = RaycastParams.new()
terrainOnly.FilterType = Enum.RaycastFilterType.Include
terrainOnly.FilterDescendantsInstances = { workspace.Terrain }

-- Terrain surface height at (x, z). Smooth terrain's surface is NOT at the fill boundary you asked for:
-- always measure before placing ground parts.
function K.groundY(x: number, z: number, fallback: number?): number
	local r = workspace:Raycast(Vector3.new(x, 500, z), Vector3.new(0, -1000, 0), terrainOnly)
	return r and r.Position.Y or (fallback or 0)
end

-- Ensure nested folders: K.folder(workspace, "Lobby/Map/Decor")
function K.folder(parent: Instance, path: string): Instance
	local cur = parent
	for name in string.gmatch(path, "[^/]+") do
		local f = cur:FindFirstChild(name)
		if not f then f = Instance.new("Folder"); f.Name = name; f.Parent = cur end
		cur = f
	end
	return cur
end

-- Call fn(i, angle, position) for n points on a circle (angle 0 = -Z / "north", clockwise towards +X).
function K.around(n: number, radius: number, centre: Vector3, fn: (number, number, Vector3) -> ())
	for i = 1, n do
		local a = (i - 1) / n * 2 * math.pi
		fn(i, a, centre + Vector3.new(math.sin(a) * radius, 0, -math.cos(a) * radius))
	end
end

-- Count parts / lights under an instance (performance budget check).
function K.budget(root: Instance): string
	local parts, meshes, lights, guis = 0, 0, 0, 0
	for _, d in ipairs(root:GetDescendants()) do
		if d:IsA("MeshPart") then meshes += 1; parts += 1
		elseif d:IsA("BasePart") then parts += 1
		elseif d:IsA("Light") then lights += 1
		elseif d:IsA("SurfaceGui") or d:IsA("BillboardGui") then guis += 1 end
	end
	return string.format("parts=%d (meshes %d) lights=%d guis=%d", parts, meshes, lights, guis)
end

return K
```
