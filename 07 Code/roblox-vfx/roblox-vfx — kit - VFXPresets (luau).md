---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-vfx/kit/VFXPresets.luau"
lines: 344
---
> Код из `rstudio-skills/roblox-vfx/kit/VFXPresets.luau` (2026-12-06, 62ff3a5, 344 строк). Карточка: [[roblox-vfx]] · Репозиторий: [[rstudio-skills]]

```lua
--!strict
-- VFXPresets: every effect from the source folders (VFX, WaterFall, Effects Kit) stored as DATA,
-- plus the skill's own composite effects. VFXKit builds real instances from these, so a place
-- does not need the original folders.
--
-- Item format: { class = "ParticleEmitter" | "Beam" | "PointLight", name = ..., <property> = value, EmitCount = n }
--   Only non-default properties are listed. EmitCount = how many particles :Emit() sends for a burst.
-- Composite format: { kind = "burst" | "loop", items = { item, item, ... }, light = {...}? , note = "..." }

local function C(r: number, g: number, b: number) return Color3.fromRGB(r, g, b) end
local function V2(x: number, y: number) return Vector2.new(x, y) end
local function V3(x: number, y: number, z: number) return Vector3.new(x, y, z) end
local function NR(a: number, b: number) return NumberRange.new(a, b) end
local function NS(k: { { number } }): NumberSequence
	local t = {}
	for _, p in k do t[#t + 1] = NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0) end
	return NumberSequence.new(t)
end
local function CS(k: { any }): ColorSequence
	local t = {}
	for _, p in k do t[#t + 1] = ColorSequenceKeypoint.new(p[1], p[2]) end
	return ColorSequence.new(t)
end

-- common curves
local GROW5 = NS{{0,1},{0.1,2.639},{0.2,3.323},{0.3,3.809},{0.4,4.175},{0.5,4.455},{0.6,4.665},{0.7,4.819},{0.8,4.922},{0.9,4.981},{1,5}}
local SHRINK7 = NS{{0,7},{0.1,4.132},{0.2,2.934},{0.3,2.085},{0.4,1.444},{0.5,0.954},{0.6,0.585},{0.7,0.317},{0.8,0.136},{0.9,0.033},{1,0}}
local FADE_MID = NS{{0,0.6},{0.4,0.1,0.1},{0.924,0.368,0.013},{1,1}}
local SMOKE_T = NS{{0,1},{0.158,0.611},{0.74,0.557},{0.881,0.686},{1,1}}
local BEAM_FADE = NS{{0,0},{1,1}}

local P = {}

---------------------------------------------------------------------------------------------------
-- 1. VFX folder (tycoon-style one-shot bursts, all Enabled=false + EmitCount)
---------------------------------------------------------------------------------------------------
local function cashLike(col: Color3, col2: Color3, bright: number, emission: boolean)
	local cs = CS{{0,col},{1,col2}}
	return {
		{class="ParticleEmitter",name="RingFlip",Texture="rbxassetid://98788923842276",Color=cs,Size=GROW5,LightEmission=emission and 1 or 0,Brightness=bright,Lifetime=NR(0.54,0.54),Speed=NR(0.001,0.001),Rotation=NR(-360,360),LockedToPart=true,FlipbookLayout="Grid4x4",FlipbookMode="OneShot",Enabled=false,EmitCount=1},
		{class="ParticleEmitter",name="Flash",Texture="rbxassetid://12402888086",Color=cs,Size=SHRINK7,Brightness=bright,Lifetime=NR(0.1,0.1),Speed=NR(0.001,0.001),Rotation=NR(-360,360),LockedToPart=true,Enabled=false,EmitCount=1},
		{class="ParticleEmitter",name="Sparks",Texture="rbxassetid://13694920592",Color=cs,Size=NS{{0,0},{0.099,0.875},{1,0}},Brightness=bright,Lifetime=NR(0.54,0.54),Speed=NR(2,34),SpreadAngle=V2(360,-360),Rotation=NR(-360,360),RotSpeed=NR(-125,125),Drag=8,LockedToPart=true,Enabled=false,EmitCount=7},
		{class="ParticleEmitter",name="GlowDisc",Texture="rbxassetid://15556583761",Color=cs,Size=NS{{0,8},{1,8}},Transparency=NS{{0,1},{0.361,0.419},{1,1}},Brightness=bright,Lifetime=NR(0.5,0.5),Speed=NR(0.001,0.001),Rotation=NR(-360,360),LockedToPart=true,Enabled=false,EmitCount=1},
		{class="ParticleEmitter",name="BurstFlip",Texture="rbxassetid://11845281419",Color=cs,Size=GROW5,LightEmission=1,Brightness=bright,Lifetime=NR(0.34,0.34),Speed=NR(0.001,0.001),Rotation=NR(-360,360),LockedToPart=true,FlipbookLayout="Grid4x4",FlipbookMode="OneShot",Enabled=false,EmitCount=1},
	}
end

local cash = cashLike(C(165,215,138), C(0,219,45), 2, false)
table.insert(cash, 1, {class="ParticleEmitter",name="CircleFlip",Texture="rbxassetid://126034245450101",Color=CS{{0,C(162,255,128)},{1,C(162,255,128)}},Size=GROW5,Transparency=NS{{0,0},{0.448,0.194},{1,1}},Brightness=2,Lifetime=NR(0.54,0.54),Speed=NR(0.001,0.001),Rotation=NR(-360,360),LockedToPart=true,FlipbookLayout="Grid4x4",FlipbookMode="OneShot",Enabled=false,EmitCount=1})
table.insert(cash, 2, {class="ParticleEmitter",name="PixelCircle",Texture="rbxassetid://11817698226",Color=CS{{0,C(162,255,128)},{1,C(162,255,128)}},Size=GROW5,Transparency=NS{{0,0},{0.448,0.194},{1,1}},Brightness=2,Lifetime=NR(0.54,0.54),Speed=NR(0.001,0.001),Rotation=NR(-360,360),LockedToPart=true,FlipbookLayout="Grid8x8",FlipbookMode="OneShot",Enabled=false,EmitCount=1})
table.insert(cash, {class="ParticleEmitter",name="Confetti",Texture="rbxassetid://17006057288",Color=CS{{0,C(141,255,92)},{1,C(141,255,92)}},Size=NS{{0,0.1},{0.099,0.975},{1,0.1}},Brightness=2,Lifetime=NR(0.5,0.9),Speed=NR(20,54),SpreadAngle=V2(360,-360),Rotation=NR(-360,360),RotSpeed=NR(-250,250),Acceleration=V3(0,-15,0),Drag=8,ShapeStyle="Surface",LockedToPart=true,FlipbookLayout="Grid8x8",FlipbookMode="OneShot",Enabled=false,EmitCount=30})

P.CashClaimed = { kind = "burst", items = cash, note = "Source: VFX/CashClaimed. Green money pop: flipbook rings, flash, sparks, glow disc, 30 confetti bits. Recolour for gems/coins." }
P.Upgrade = { kind = "burst", items = cashLike(C(255,165,92), C(255,165,92), 5, true), note = "Source: VFX/Upgrade. Orange level-up pop (same build as CashClaimed, brighter, no confetti)." }

---------------------------------------------------------------------------------------------------
-- 2. WaterFall folder
---------------------------------------------------------------------------------------------------
P.Waterfall = {
	kind = "loop",
	note = "Source: WaterFall/WaterFall. Two curved beams from a top lip (a0) to a pool (a1, ~31 studs lower) + a foam emitter at the bottom. Build with VFXKit.waterfall(top, bottom).",
	items = {
		{class="Beam",name="WaterBody",Texture="",Color=CS{{0,C(106,171,255)},{1,C(106,171,255)}},Transparency=NS{{0,1},{0.1,0.625},{0.899,0.656},{1,1}},Width0=10,Width1=20,CurveSize0=13,CurveSize1=-3,Segments=7,TextureSpeed=1.611},
		{class="Beam",name="WaterShimmer",Texture="rbxassetid://9592115323",Transparency=NS{{0,1},{0.502,0},{1,1}},LightEmission=1,LightInfluence=1,Width0=10,Width1=20,CurveSize0=14,CurveSize1=-4,Segments=7,TextureLength=0.625,TextureSpeed=1.611},
		{class="ParticleEmitter",name="Foam",Texture="rbxassetid://304113188",Size=NS{{0,4.813},{0.704,7.313,1},{1,8.125,1.875}},Transparency=NS{{0,1},{0.098,0.494},{0.9,0.494},{1,1}},LightEmission=0.4,Lifetime=NR(1,1),Rate=25,Speed=NR(0,0),Rotation=NR(-180,180),RotSpeed=NR(-90,90),EmissionDirection="Front"},
	},
}
P.Current = {
	kind = "loop",
	note = "Source: WaterFall/current. Flat shimmering beam (34 studs, width 15) between two invisible parts lying on water: a river current / conveyor of light.",
	items = { {class="Beam",name="Current",Texture="rbxassetid://9592115323",Transparency=NS{{0,1},{0.502,0},{1,1}},LightEmission=1,LightInfluence=1,Width0=15,Width1=15} },
}
P.WaveSpot = {
	kind = "loop",
	note = "Source: WaterFall/WaveSpot. Slow ripple rings growing on a flat surface (Orientation VelocityPerpendicular, emit up). Fishing spot / interact spot / landing marker.",
	items = { {class="ParticleEmitter",name="Ripple",Texture="rbxassetid://9591321790",Size=NS{{0,1.687},{1,10}},Transparency=NS{{0,1},{0.094,0.744},{0.198,0.412},{0.327,0.156},{0.503,0},{0.667,0.113},{0.796,0.262},{0.942,0.75},{1,1}},LightEmission=1,LightInfluence=0.05,Brightness=0.415,Lifetime=NR(1,1),Rate=3,Speed=NR(0.4,0.4),Rotation=NR(75,75),RotSpeed=NR(-50,50),Orientation="VelocityPerpendicular",LockedToPart=true,TimeScale=0.3} },
}
P.WaterSurface = {
	kind = "surface",
	note = "Source: WaterFall/WaterEffect. Glass part (0.33,0.67,1) T=0.75 + Texture 6126332496 on Top, 28x28 studs, T=0.95. Scroll OffsetStudsU/V in a script for moving water. MeshPart 7570708063 (Glass, T=0.15) is the caustic plane.",
	texture = "rbxassetid://6126332496", studsPerTile = 28,
}

---------------------------------------------------------------------------------------------------
-- 3. Effects Kit: looping ambient emitters (names from what the texture shows)
---------------------------------------------------------------------------------------------------
local function E(t: { [string]: any }) t.class = "ParticleEmitter"; t.LightInfluence = t.LightInfluence or 1; t.LockedToPart = true; return { kind = "loop", items = { t } } end
local GREY = CS{{0,C(170,170,170)},{1,C(170,170,170)}}
local GREY2 = CS{{0,C(149,149,149)},{1,C(149,149,149)}}
P.SwirlWisp = E{name="SwirlWisp",Texture="rbxassetid://5726444189",Color=GREY,Size=NS{{0,0.649},{1,3.676}},Transparency=NS{{0,1},{0.4,0},{0.924,0.368,0.013},{1,1}},LightEmission=0.6,Lifetime=NR(5,5),Speed=NR(1,1),SpreadAngle=V2(3,3),Rotation=NR(-100,100),RotSpeed=NR(-500,-500),EmissionDirection="Front",Orientation="VelocityPerpendicular"} -- EK2
P.GlowPulse = E{name="GlowPulse",Texture="rbxassetid://75202463",Color=GREY,Size=NS{{0,1.5},{1,1.5}},Transparency=NS{{0,0.6},{0.4,0.1,0.1},{0.924,0.368,0.013},{1,1}},LightEmission=1,Lifetime=NR(2,3),Rate=5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50)} -- EK3
P.LightningFlicker = E{name="LightningFlicker",Texture="rbxassetid://6354867625",Size=NS{{0,3},{1,3}},Transparency=NS{{0,1},{0.75,1},{0.8,0},{0.9,1},{1,1}},LightEmission=1,Lifetime=NR(3,3),Rate=0.7,Speed=NR(0,0),SpreadAngle=V2(-360,360),Rotation=NR(-5,-5),Orientation="FacingCameraWorldUp"} -- EK66
P.MusicNotesBlue = E{name="MusicNotes",Texture="rbxassetid://6337277439",Color=CS{{0,C(0,38,255)},{1,C(0,38,255)}},Size=NS{{0,1},{1,2.162}},Transparency=NS{{0,1},{0.097,0.319},{0.829,0.55},{0.898,1},{1,1}},LightEmission=1,Lifetime=NR(2,2),Rate=0.5,Speed=NR(0,0),Rotation=NR(-30,30),RotSpeed=NR(-50,50),Drag=1} -- EK67
P.CatGlow = E{name="CatGlow",Texture="rbxassetid://6422188442",Color=CS{{0,C(255,145,66)},{1,C(255,145,66)}},Size=NS{{0,1,0.741},{0.05,1.48,0.4},{1,0.556}},Transparency=NS{{0,1},{0.154,0.031},{1,1}},LightEmission=1,Lifetime=NR(1.75,1.75),Rate=5,Speed=NR(2,2),SpreadAngle=V2(10,10)} -- EK68/69 (the kit's id had a stray ' and did not load)
P.StarGlowPulse = E{name="StarGlowPulse",Texture="rbxassetid://1454292685",Color=GREY,Size=NS{{0,0},{0.5,2.5,0.5},{1,0}},Transparency=FADE_MID,LightEmission=1,Lifetime=NR(2,3),Rate=5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50),ZOffset=1} -- EK70
P.PetalsPink = E{name="PetalsPink",Texture="rbxassetid://6602413638",Color=CS{{0,C(255,195,237)},{1,C(255,195,237)}},Size=NS{{0,0.4},{1,0.4}},Transparency=NS{{0,0.9},{0.402,0.346,0.1},{1,1}},LightEmission=0.5,Lifetime=NR(4,5),Rate=1,Speed=NR(0.5,0.5),SpreadAngle=V2(100,-100),Rotation=NR(-360,360),RotSpeed=NR(-50,50),Acceleration=V3(2,-3,0),Drag=1,EmissionDirection="Bottom"} -- EK71
P.SparkleBurstGlow = E{name="SparkleBurstGlow",Texture="rbxassetid://243728166",Color=GREY,Size=NS{{0,1},{0.5,2,0.5},{1,1}},Transparency=FADE_MID,LightEmission=0.6,Lifetime=NR(2,3),Rate=5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50)} -- EK72
P.StarsRising = E{name="StarsRising",Texture="rbxassetid://6590251003",Size=NS{{0,0.5},{1,0.5}},Transparency=NS{{0,1},{0.158,0},{0.84,0},{0.896,0},{1,1}},LightEmission=0.6,Lifetime=NR(2,2),Rate=8,Speed=NR(3,3),SpreadAngle=V2(50,50),Rotation=NR(-360,360),RotSpeed=NR(-150,-150)} -- EK73
P.SnowDrift = E{name="SnowDrift",Texture="rbxassetid://4382847970",Size=NS{{0,2},{0.1,1.5},{0.8,1.25},{1,1.25}},Transparency=NS{{0,1},{0.2,0.7},{0.5,0.8},{0.8,0.9},{0.9,1},{1,1}},LightEmission=1,Lifetime=NR(2,3),Rate=5,Speed=NR(2,3),SpreadAngle=V2(20,-20),Rotation=NR(-360,360),RotSpeed=NR(-100,100),Drag=0.2,EmissionDirection="Right",ZOffset=3} -- EK74
P.Ghosts = E{name="Ghosts",Texture="rbxassetid://242213983",Size=NS{{0,1},{1,2.162}},Transparency=NS{{0,1},{0.167,0.676},{0.682,0.411},{0.917,0.789},{1,1}},LightEmission=1,Lifetime=NR(2,2),Rate=0.5,Speed=NR(0,0),Rotation=NR(-10,10),RotSpeed=NR(-20,20),Drag=1} -- EK75
P.SmokeSoft = E{name="SmokeSoft",Texture="rbxassetid://528256032",Color=GREY2,Size=NS{{0,2.75},{1,2.75}},Transparency=SMOKE_T,LightEmission=0.6,Lifetime=NR(3,4),Rate=8,Speed=NR(2,2),SpreadAngle=V2(30,30),Rotation=NR(-10,10),RotSpeed=NR(-20,20),Drag=0.2} -- EK76
P.MagicSparkCyan = E{name="MagicSparkCyan",Texture="rbxassetid://755925534",Color=GREY2,Size=NS{{0,1.622},{1,2.216}},Transparency=SMOKE_T,LightEmission=0.8,Lifetime=NR(3,4),Rate=10,Speed=NR(1.5,1.5),SpreadAngle=V2(15,15),Rotation=NR(-360,360),RotSpeed=NR(-20,20),Drag=0.2} -- EK77
P.MusicNoteRed = E{name="MusicNote",Texture="rbxassetid://6337279363",Color=CS{{0,C(255,0,0)},{1,C(255,0,0)}},Size=NS{{0,1},{1,2.162}},Transparency=NS{{0,1},{0.097,0.319},{0.829,0.55},{0.898,1},{1,1}},LightEmission=1,Lifetime=NR(2,2),Rate=0.5,Speed=NR(0,0),Rotation=NR(-30,30),RotSpeed=NR(-50,50),Drag=1} -- EK80
P.FairyDust = E{name="FairyDust",Texture="rbxassetid://283710844",Color=CS{{0,C(206,152,250)},{1,C(206,152,250)}},Size=NS{{0,1},{0.801,0.811},{1,1.568}},Transparency=NS{{0,1},{0.047,0.016,0.012},{0.4,0.1,0.1},{1,1}},LightEmission=0.85,Lifetime=NR(15,15),Speed=NR(0.75,0.75),Rotation=NR(50,50),RotSpeed=NR(50,50),ZOffset=2} -- EK82 (Rate 0 in the kit: set Rate)
P.LightBurstPulse = E{name="LightBurstPulse",Texture="rbxassetid://917186750",Color=GREY,Size=NS{{0,2},{0.5,2.5,0.5},{1,2}},Transparency=FADE_MID,LightEmission=0.6,Lifetime=NR(2,3),Rate=5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50),ZOffset=1} -- EK83
P.Sparkler = { kind = "loop", items = { -- EK84
	{class="ParticleEmitter",name="Fizz",Texture="rbxassetid://6479341134",Size=NS{{0,0.5},{0.45,0.1},{1,0.5}},Transparency=NS{{0,1},{0.3,0.2},{0.5,1},{0.7,0.2},{1,1}},LightEmission=1,LightInfluence=1,Lifetime=NR(0.4,0.4),Rate=22,Speed=NR(2,2),SpreadAngle=V2(-360,360),Rotation=NR(-360,360),RotSpeed=NR(-360,360),LockedToPart=true},
	{class="ParticleEmitter",name="Core",Texture="rbxassetid://6479341134",Color=CS{{0,C(238,255,124)},{1,C(238,255,124)}},Size=NS{{0,0.6},{0.45,0.3},{1,0.6}},Transparency=NS{{0,1},{0.3,0.2},{0.5,1},{0.7,0.2},{1,1}},LightEmission=1,LightInfluence=1,Lifetime=NR(0.4,0.4),Rate=22,Speed=NR(0,0),SpreadAngle=V2(-10,10),Rotation=NR(-360,360),RotSpeed=NR(-360,360),ZOffset=0.1,LockedToPart=true},
	{class="PointLight",name="Light",Color=C(213,180,143),Brightness=10,Range=0.5},
} }
P.HeartsPink = E{name="Hearts",Texture="rbxassetid://6479321476",Color=CS{{0,C(255,93,131)},{1,C(255,93,131)}},Size=NS{{0,0.5},{1,0.5}},Transparency=NS{{0,1},{0.158,0},{0.84,0},{0.896,0},{1,1}},LightEmission=0.8,Lifetime=NR(2,2),Rate=8,Speed=NR(2,2),SpreadAngle=V2(30,30),Rotation=NR(-10,10),RotSpeed=NR(-20,20)} -- EK85
P.LightningBranch = E{name="LightningBranch",Texture="rbxassetid://6369896729",Size=NS{{0,3},{1,3}},Transparency=NS{{0,1},{0.25,1},{0.3,0},{0.4,1},{1,1}},LightEmission=1,Lifetime=NR(3,3),Rate=0.7,Speed=NR(0,0),SpreadAngle=V2(-360,360),Rotation=NR(-5,-5)} -- EK86
P.StarRays = E{name="StarRays",Texture="rbxassetid://243728206",Color=GREY,Size=NS{{0,1},{0.5,2.5,0.5},{1,1}},Transparency=FADE_MID,LightEmission=1,Lifetime=NR(2,3),Rate=5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50),ZOffset=1} -- EK88
P.Constellation = E{name="Constellation",Texture="rbxassetid://6479253935",Color=GREY2,Size=NS{{0,1.622},{1,2.216}},Transparency=SMOKE_T,LightEmission=1,Lifetime=NR(3,4),Rate=10,Speed=NR(1.5,1.5),SpreadAngle=V2(15,15),Rotation=NR(-10,10),RotSpeed=NR(-20,20),Drag=0.2} -- EK90
P.SnowflakesTiny = E{name="Snowflakes",Texture="rbxassetid://42427179",Size=NS{{0,0.05},{1,0.05}},Transparency=NS{{0,0.9},{0.408,0.589,0.1},{1,1}},LightEmission=1,Lifetime=NR(3,4),Rate=15,Speed=NR(1,1),Rotation=NR(-360,360),RotSpeed=NR(-50,50),EmissionDirection="Bottom"} -- EK91
P.FireworksGold = { kind = "loop", items = { -- EK92
	{class="ParticleEmitter",name="Firework",Texture="rbxassetid://6110499276",Color=CS{{0,C(255,222,55)},{1,C(255,222,55)}},Size=NS{{0,4},{1,4}},Transparency=NS{{0,1},{0.2,1},{0.25,0.1},{0.5,0.1},{0.55,1},{1,1}},LightEmission=1,LightInfluence=1,Lifetime=NR(3,3),Rate=0.2,Speed=NR(1,1),SpreadAngle=V2(20,-20),Rotation=NR(-15,15),RotSpeed=NR(-10,10),Drag=1,ZOffset=2,LockedToPart=true},
	{class="PointLight",name="Light",Brightness=6,Range=7},
} }
P.Rain = E{name="Rain",Texture="rbxassetid://419625073",Color=CS{{0,C(28,194,147)},{1,C(28,194,147)}},Size=NS{{0,0.4},{1,0.4}},Transparency=NS{{0,0.9},{0.402,0.346,0.1},{1,1}},LightEmission=0.2,Lifetime=NR(0.5,1),Rate=15,Speed=NR(10,10),Acceleration=V3(0,-10,0),Drag=1,EmissionDirection="Bottom",Orientation="FacingCameraWorldUp"} -- EK93
P.SwirlRing = E{name="SwirlRing",Texture="rbxassetid://3916186365",Color=GREY,Size=NS{{0,2},{1,2}},Transparency=NS{{0,1},{0.4,0.1},{0.924,0.368,0.013},{1,1}},LightEmission=0.6,Lifetime=NR(5,5),Rate=1,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50),ZOffset=1} -- EK94
P.GreenEmbers = E{name="GreenEmbers",Texture="rbxasset://textures/particles/fire_sparks_main.dds",Color=CS{{0,C(82,255,102)},{1,C(82,255,102)}},Size=NS{{0,1},{0.801,0.811},{1,1.568}},Transparency=NS{{0,0},{0.961,0},{1,1}},LightEmission=1,Lifetime=NR(10,10),Rate=25,Speed=NR(1,1),Rotation=NR(50,50),RotSpeed=NR(50,50),ZOffset=2} -- EK95
P.NeedleFlare = E{name="NeedleFlare",Texture="rbxassetid://1053548563",Color=GREY,Size=NS{{0,1},{0.5,2,0.5},{1,1}},Transparency=NS{{0,1},{0.4,0.1,0.1},{0.924,0.368,0.013},{1,1}},LightEmission=1,Lifetime=NR(2,3),Rate=7,Speed=NR(0,0),Rotation=NR(-360,360),RotSpeed=NR(-50,50)} -- EK98
P.Twinkle = E{name="Twinkle",Texture="rbxassetid://669133414",Color=GREY,Size=NS{{0,1},{0.542,2},{1,1}},Transparency=NS{{0,1},{0.2,0},{0.8,0},{1,1}},LightEmission=1,Lifetime=NR(1,1),Rate=0.5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(160,160)} -- EK100
P.SmokeBig = E{name="SmokeBig",Texture="rbxassetid://2122546039",Color=GREY2,Size=NS{{0,1.622},{1,2.216}},Transparency=SMOKE_T,LightEmission=0.4,Lifetime=NR(3,4),Rate=10,Speed=NR(1.5,1.5),SpreadAngle=V2(15,15),Rotation=NR(-10,10),RotSpeed=NR(-20,20),Drag=0.2} -- EK101
P.LeavesGreen = E{name="Leaves",Texture="rbxassetid://6475162564",Color=CS{{0,C(24,90,29)},{1,C(24,90,29)}},Size=NS{{0,0.3},{1,0.3}},Transparency=NS{{0,0.9},{0.402,0},{1,1}},LightEmission=0.6,Lifetime=NR(4,5),Rate=10,Speed=NR(0.5,0.5),SpreadAngle=V2(100,-100),Rotation=NR(-360,360),RotSpeed=NR(-50,50),Acceleration=V3(2,-3,0),Drag=1,EmissionDirection="Bottom"} -- EK103
P.PetalsPink2 = E{name="Petals",Texture="rbxassetid://6602421253",Color=CS{{0,C(255,195,237)},{1,C(255,195,237)}},Size=NS{{0,0.4},{1,0.4}},Transparency=NS{{0,0.9},{0.402,0.346,0.1},{1,1}},LightEmission=0.5,Lifetime=NR(4,5),Rate=1,Speed=NR(0.5,0.5),SpreadAngle=V2(100,-100),Rotation=NR(-360,360),RotSpeed=NR(-50,50),Acceleration=V3(2,-3,0),Drag=1,EmissionDirection="Bottom"} -- EK104
P.ElectricBlue = E{name="ElectricBlue",Texture="rbxassetid://6479313834",Color=CS{{0,C(165,192,255)},{1,C(165,192,255)}},Size=NS{{0,1},{0.45,2},{1,1}},Transparency=NS{{0,1},{0.3,0.2},{0.5,1},{0.7,0.2},{1,1}},LightEmission=1,Lifetime=NR(1,1),Rate=22,Speed=NR(0,0),SpreadAngle=V2(-10,10),Rotation=NR(-360,360),RotSpeed=NR(-100,100),ZOffset=1} -- EK105
P.MusicNoteYellow = E{name="MusicNote",Texture="rbxassetid://6337281108",Color=CS{{0,C(252,255,47)},{1,C(252,255,47)}},Size=NS{{0,1},{1,2.162}},Transparency=NS{{0,1},{0.097,0.319},{0.829,0.55},{0.898,1},{1,1}},LightEmission=1,Lifetime=NR(2,2),Rate=0.5,Speed=NR(0,0),Rotation=NR(-30,30),RotSpeed=NR(-50,50),Drag=1} -- EK106
P.DustBurst = E{name="DustBurst",Texture="rbxassetid://243728104",Color=GREY,Size=NS{{0,1},{0.5,1.5,0.5},{1,1}},Transparency=FADE_MID,LightEmission=1,Lifetime=NR(2,3),Rate=5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50),ZOffset=1} -- EK107
P.DarkBurst = E{name="DarkBurst",Texture="rbxassetid://1084999891",Color=GREY,Size=NS{{0,2},{0.5,3},{1,2}},Transparency=NS{{0,1},{0.2,0},{0.8,0},{1,1}},LightEmission=1,Lifetime=NR(2,3),Rate=3,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(60,60)} -- EK110
P.TwinkleStar = E{name="TwinkleStar",Texture="rbxassetid://298984512",Color=GREY,Size=NS{{0,1},{0.542,2},{1,1}},Transparency=NS{{0,1},{0.2,0},{0.8,0},{1,1}},LightEmission=1,Lifetime=NR(1,1),Rate=0.5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(160,160)} -- EK111
P.HaloArc = E{name="HaloArc",Texture="rbxassetid://1084965356",Color=GREY,Size=NS{{0,2},{1,2}},Transparency=NS{{0,1},{0.4,0},{0.924,0.368,0.013},{1,1}},LightEmission=1,Lifetime=NR(7,7),Rate=1,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50),ZOffset=1} -- EK112
P.EmberSwirl = E{name="EmberSwirl",Texture="rbxassetid://6479250779",Color=CS{{0,C(170,88,46)},{1,C(170,88,46)}},Size=NS{{0,2},{1,2}},Transparency=NS{{0,1},{0.4,0.1},{0.924,0.368,0.013},{1,1}},LightEmission=0.8,Lifetime=NR(5,5),Rate=5,Speed=NR(0,0),Rotation=NR(-360,360),RotSpeed=NR(50,50),ZOffset=1} -- EK114
P.StarfieldDrift = E{name="StarfieldDrift",Texture="rbxassetid://1084976679",Size=NS{{0,2},{0.1,1.5},{0.8,1.25},{1,1.25}},Transparency=NS{{0,1},{0.2,0.7},{0.5,0.8},{0.8,0.9},{0.9,1},{1,1}},LightEmission=1,Lifetime=NR(2,3),Rate=6,Speed=NR(2,3),SpreadAngle=V2(20,-20),Rotation=NR(-360,360),RotSpeed=NR(-100,100),Drag=0.2,EmissionDirection="Right",ZOffset=3} -- EK116
P.RingPulse = E{name="RingPulse",Texture="rbxassetid://6707322206",Size=NS{{0,0.35},{1,2.8}},Transparency=NS{{0,1},{0.487,0.3},{1,1}},LightEmission=1,Lifetime=NR(3,3),Rate=0.5,Speed=NR(0,0)} -- EK117
P.RadialRays = E{name="RadialRays",Texture="rbxassetid://1084975295",Color=GREY,Size=NS{{0,1},{0.5,2,0.5},{1,1}},Transparency=FADE_MID,LightEmission=1,Lifetime=NR(2,3),Rate=5,Speed=NR(0,0),Rotation=NR(-100,100),RotSpeed=NR(50,50),ZOffset=1} -- EK118
P.SmokeCloud = E{name="SmokeCloud",Texture="rbxassetid://1946917526",Color=GREY2,Size=NS{{0,2.75},{1,2.75}},Transparency=SMOKE_T,LightEmission=0.4,Lifetime=NR(3,4),Rate=8,Speed=NR(2,2),SpreadAngle=V2(30,30),Rotation=NR(-10,10),RotSpeed=NR(-20,20),Drag=0.2} -- EK119
P.DustCloud = E{name="DustCloud",Texture="rbxassetid://933102662",Color=GREY2,Size=NS{{0,2.75},{1,4.162}},Transparency=SMOKE_T,LightEmission=0.4,Lifetime=NR(3,4),Rate=5,Speed=NR(2,2),SpreadAngle=V2(20,-20),Rotation=NR(-10,10),RotSpeed=NR(-20,20),Drag=0.2} -- EK120
P.LeavesMaple = E{name="LeavesMaple",Texture="rbxassetid://915916073",Color=CS{{0,C(98,179,73)},{1,C(98,179,73)}},Size=NS{{0,0.4},{1,0.4}},Transparency=NS{{0,0.9},{0.429,0},{0.807,0},{1,1}},LightEmission=0.5,Lifetime=NR(4,5),Rate=10,Speed=NR(0.5,0.5),SpreadAngle=V2(100,-100),Rotation=NR(-360,360),RotSpeed=NR(-50,50),Acceleration=V3(2,-3,0),Drag=1,EmissionDirection="Bottom"} -- EK121

---------------------------------------------------------------------------------------------------
-- 4. Effects Kit beams (texture strips; all built as LightEmission 1, width 4, fade 0 -> 1 in the kit)
--    Use VFXKit.beam(a0, a1, "Beams.<name>", overrides). The strip runs along the beam.
---------------------------------------------------------------------------------------------------
P.Beams = {
	PixelGlitch      = { tex = 5059527230, TextureLength = 0.1, TextureSpeed = 0.1 }, -- EK4
	SparkleStrip     = { tex = 5319767042 },  -- EK5
	RuneStrip        = { tex = 5320411483 },  -- EK7
	ThinGlow         = { tex = 5889875399, TextureLength = 0.1 }, -- EK10 (laser core)
	DottedSymbols    = { tex = 5320395820 },  -- EK11
	WavyBand         = { tex = 5638167770, TextureLength = 2.625, TextureSpeed = 3 }, -- EK14
	Squiggle         = { tex = 5638168605 },  -- EK15
	BlobChain        = { tex = 5638168890 },  -- EK16
	TribalEnergy     = { tex = 5638167113 },  -- EK19
	ChainFence       = { tex = 5638199267 },  -- EK22 (diamond mesh)
	SmokeTwist       = { tex = 5259589000 },  -- EK28
	Scanlines        = { tex = 5319760646 },  -- EK29
	CrystalFacets    = { tex = 5889857268, LightEmission = 0.3 }, -- EK30
	VerticalLines    = { tex = 5259392291 },  -- EK33
	Stripes          = { tex = 5638169715 },  -- EK36
	WobblyBand       = { tex = 5320409098 },  -- EK37
	NoiseEnergy      = { tex = 5320401463 },  -- EK41
	Static           = { tex = 5638170046 },  -- EK42
	OrnateEnergy     = { tex = 5319763670 },  -- EK43
	JaggedElectric   = { tex = 5259508588 },  -- EK44
	Chevron          = { tex = 1274380363 },  -- EK47  (conveyor / direction arrow)
	Braided          = { tex = 5638169137 },  -- EK48
	LightningHelix   = { tex = 1134824633 },  -- EK49  (black bg: keep LightEmission 1)
	BeadChain        = { tex = 5259529792 },  -- EK51
	BoneLink         = { tex = 5320412694 },  -- EK55
	NoiseOrnate      = { tex = 5320407484 },  -- EK56
	SmokeStrip       = { tex = 5259350470 },  -- EK57
	Ribbon           = { tex = 5320412027 },  -- EK59
	LaserWide        = { tex = 5309396574 },  -- EK60
	SoftBand         = { tex = 5320396458 },  -- EK61
	WaterRibbon      = { tex = 4975465603 },  -- EK63
	LaserSoft        = { tex = 5309397920 },  -- EK65
	HazardStripes    = { tex = 5320395241 },  -- EK81
	EnergySmear      = { tex = 3517446796 },  -- EK89
	MeshNet          = { tex = 5889807991 },  -- EK96
	NoiseColumn      = { tex = 5059575678 },  -- EK97
	JaggedColumn     = { tex = 5059556437 },  -- EK122
	RaggedColumn     = { tex = 5320396964 },  -- EK124
	ChevronReverse   = { tex = 1274378728, TextureSpeed = -1 }, -- EK127
	SpeedLines       = { tex = 5259318941, TextureLength = 0.25, TextureSpeed = 0.5 }, -- EK132
	Bubbles          = { tex = 5319767945 },  -- EK133
	SineWave         = { tex = 5259486177 },  -- EK135 (DNA / double sine)
	OrnateColumn     = { tex = 5311021681 },  -- EK138
	ConstellationStrip = { tex = 5325351689 }, -- EK139
	Squiggles        = { tex = 5320400553 },  -- EK140
	Grid             = { tex = 123310848 },   -- EK143
	Capsule          = { tex = 5320460025, TextureLength = 0.1 }, -- EK145
	Heartbeat        = { tex = 5830549480 },  -- EK146 (ECG line)
	SquareFrame      = { tex = 5889822044 },  -- EK147
	StaticLines      = { tex = 5309396094 },  -- EK152
	NoiseField       = { tex = 5319761683, TextureLength = 0.1, TextureSpeed = 0.1 }, -- EK153
	ColumnHard       = { tex = 5309397437 },  -- EK156
	DotMesh          = { tex = 79443127 },    -- EK157
	SparklePattern   = { tex = 5259455940 },  -- EK158
	SoftColumn       = { tex = 5319757616 },  -- EK160
	DottedColumn     = { tex = 5311019692 },  -- EK161
	RaggedColumn2    = { tex = 5311021013 },  -- EK163
	Bubbles2         = { tex = 5320461870 },  -- EK167
	Scribble         = { tex = 5059416965 },  -- EK168
	Column           = { tex = 5059545109 },  -- EK169
	LightningBolt    = { tex = 446111271 },   -- EK170
	ColumnTorn       = { tex = 5311020240 },  -- EK174
	OrnateFaint      = { tex = 5320399816 },  -- EK176
	Shimmer          = { tex = 9592115323 },  -- WaterFall shimmer (soft vertical strands)
}
P.BeamDefaults = { Transparency = BEAM_FADE, LightEmission = 1, LightInfluence = 1, Width0 = 4, Width1 = 4, FaceCamera = true }

---------------------------------------------------------------------------------------------------
-- 5. Effects Kit hologram textures: Part Material = ForceField + SpecialMesh (FileMesh) TextureId.
--    ForceField scrolls/animates the mesh texture and tints it with the part Color.
---------------------------------------------------------------------------------------------------
P.Holograms = {
	TunnelSquares = 4504367541, -- EK126 purple/orange nested squares
	PlasmaNoise   = 5101923607, -- EK177 blue/purple plasma
	CheckerShift  = 6048826473, -- EK178 cyan->red checker
	HexTiles      = 6048969636, -- EK179 teal/red hex tiles
	HexGrid       = 6048916817, -- EK180 hex outline grid cyan->red
	HexGradient   = 6044275872, -- EK181 hex cells red->cyan
}

---------------------------------------------------------------------------------------------------
-- 6. Composite effects made by this skill from the texture catalogue (the 5 test VFX).
--    Texture = catalogue key (VFXTextures); VFXKit turns it into rbxassetid://.
---------------------------------------------------------------------------------------------------
local WHITE = CS{{0,C(255,255,255)},{1,C(255,255,255)}}
local GOLD = CS{{0,C(255,236,140)},{1,C(255,170,40)}}
-- hot -> colour -> deep ramps (the "temperature" of a spark as it cools)
local HOT_GOLD = CS{{0,C(255,255,235)},{0.25,C(255,215,90)},{1,C(230,110,20)}}
local HOT_RED = CS{{0,C(255,240,220)},{0.3,C(255,90,70)},{1,C(170,20,40)}}
-- paper / coin flutter: Squash swings the sprite thin and back = it flips in the air
local FLUTTER = NS{{0,0},{0.1,1.6},{0.2,-0.8},{0.3,1.6},{0.4,-0.8},{0.5,1.6},{0.6,-0.8},{0.7,1.6},{0.8,-0.8},{0.9,1.6},{1,0}}
local COINFLIP = NS{{0,0},{0.08,-1.1},{0.16,0},{0.24,-1.1},{0.32,0},{0.4,-1.1},{0.48,0},{0.56,-1.1},{0.64,0},{0.72,-1.1},{0.8,0},{0.88,-1.1},{1,0}} -- negative Squash = flatter: a coin turning edge-on
local POP = NS{{0,0},{0.15,1},{1,0}} -- size: pop in fast, shrink out

-- 1) GiftBurst v2: a hit that SNAPS. Hot core sphere + crisp cross glint + mesh ring + velocity-stretched sparks
--    + fluttering paper with weight (gravity, drag) + a puff of dust that grounds it + lingering glints.
P.GiftBurst = { kind = "burst", note = "Tear hit (spammy: total 0.9 s, ~45 particles). opts.color tints the PAPER only if you set KeepColor elsewhere; default tint = everything.", items = {
	{class="Mesh",name="Core",shape="Sphere",Material="Neon",Color=C(255,250,235),size0=V3(1.5,1.5,1.5),size1=V3(6,6,6),t0=0.1,t1=1,life=0.16,KeepColor=true},
	{class="Mesh",name="Ring",shape="Ring",Material="ForceField",Color=C(255,225,150),size0=V3(2,0.4,2),size1=V3(15,0.15,15),t0=0,t1=1,life=0.35,ease="Quart"},
	{class="ParticleEmitter",name="Cross",Texture="SH015",Color=WHITE,LightEmission=1,Size=NS{{0,0},{0.25,10},{1,0}},Lifetime=NR(0.16,0.16),Speed=NR(0,0),Rotation=NR(0,45),LockedToPart=true,ZOffset=2,EmitCount=1,KeepColor=true},
	{class="ParticleEmitter",name="Flash",Texture="RS140",Color=CS{{0,C(255,240,200)},{1,C(255,180,80)}},LightEmission=1,Size=NS{{0,5},{1,9}},Transparency=NS{{0,0.1},{1,1}},Lifetime=NR(0.2,0.2),Speed=NR(0,0),LockedToPart=true,ZOffset=1,EmitCount=1},
	{class="ParticleEmitter",name="Streaks",Texture="GB001",Color=HOT_GOLD,LightEmission=1,Orientation="VelocityParallel",Size=NS{{0,0.9},{1,0}},Squash=NS{{0,1.5},{1,0.5}},Lifetime=NR(0.2,0.35),Speed=NR(35,60),SpreadAngle=V2(180,180),Drag=10,EmitCount=14},
	{class="ParticleEmitter",name="PaperRed",Texture="RS433",Color=CS{{0,C(235,45,55)},{1,C(160,15,30)}},Size=NS{{0,1.8},{1,1.2}},Squash=FLUTTER,Lifetime=NR(0.9,1.4),Speed=NR(20,34),SpreadAngle=V2(75,75),EmissionDirection="Top",Acceleration=V3(0,-60,0),Drag=3.5,Rotation=NR(0,360),RotSpeed=NR(-500,500),EmitCount=12},
	{class="ParticleEmitter",name="PaperGold",Texture="RS268",Color=GOLD,Size=NS{{0,1.4},{1,1}},Squash=FLUTTER,Lifetime=NR(0.9,1.4),Speed=NR(18,30),SpreadAngle=V2(75,75),EmissionDirection="Top",Acceleration=V3(0,-60,0),Drag=3.5,Rotation=NR(0,360),RotSpeed=NR(-500,500),EmitCount=7},
	{class="ParticleEmitter",name="Dust",Texture="RS234",Color=CS{{0,C(255,245,235)},{1,C(220,210,200)}},LightEmission=0,Size=NS{{0,2},{1,5}},Transparency=NS{{0,0.55},{1,1}},Lifetime=NR(0.5,0.7),Speed=NR(4,7),SpreadAngle=V2(180,180),Drag=6,Rotation=NR(0,360),RotSpeed=NR(-40,40),EmitCount=4,KeepColor=true},
	{class="ParticleEmitter",name="Glints",Texture="SH016",Color=WHITE,LightEmission=1,Size=POP,Lifetime=NR(0.5,0.9),Speed=NR(8,16),SpreadAngle=V2(180,180),Drag=7,Rotation=NR(0,360),RotSpeed=NR(-90,90),delay=0.06,EmitCount=7,KeepColor=true},
	{class="PointLight",name="Light",Color=C(255,210,150),Brightness=5,Range=14,life=0.25},
} }

-- 2) CoinSell v2: coins that FLIP (Squash), a gold torus pop + ring wave, a gold pillar, lingering gold dust.
P.CoinSell = { kind = "burst", note = "Sell / cash in. Coins = shaded spheres flipped by Squash; dust lingers 1.6 s so the reward feels heavy.", items = {
	{class="Mesh",name="Pop",shape="Torus",Material="Neon",Color=C(255,210,70),size0=V3(2,0.7,2),size1=V3(7,0.2,7),t0=0,t1=1,life=0.3,ease="Back"},
	{class="Mesh",name="Wave",shape="Ring",Material="ForceField",Color=C(255,190,60),size0=V3(3,0.3,3),size1=V3(18,0.1,18),t0=0.1,t1=1,life=0.55,ease="Quart"},
	{class="ParticleEmitter",name="Coins",Texture="XO001",Color=CS{{0,C(255,225,110)},{1,C(235,160,25)}},LightEmission=0.1,Size=NS{{0,0},{0.06,1.1},{0.85,1},{1,0}},Squash=COINFLIP,Lifetime=NR(1,1.4),Speed=NR(24,38),SpreadAngle=V2(32,32),EmissionDirection="Top",Acceleration=V3(0,-85,0),Drag=1,Rotation=NR(-20,20),EmitCount=22},
	{class="ParticleEmitter",name="CoinGlints",Texture="SH020",Color=WHITE,LightEmission=1,Size=POP,Lifetime=NR(0.35,0.6),Speed=NR(22,34),SpreadAngle=V2(32,32),EmissionDirection="Top",Acceleration=V3(0,-80,0),Rotation=NR(0,360),RotSpeed=NR(-300,300),EmitCount=10,KeepColor=true},
	{class="ParticleEmitter",name="GoldDust",Texture="RS140",Color=HOT_GOLD,LightEmission=1,Size=NS{{0,0.5},{1,0}},Lifetime=NR(1.2,1.8),Speed=NR(10,24),SpreadAngle=V2(50,50),EmissionDirection="Top",Acceleration=V3(0,-14,0),Drag=2,EmitCount=24},
	{class="ParticleEmitter",name="Pillar",Texture="RS054",Color=GOLD,LightEmission=1,Orientation="FacingCameraWorldUp",Size=NS{{0,3},{1,4}},Transparency=NS{{0,0.3},{1,1}},Squash=NS{{0,2},{1,3}},Lifetime=NR(0.45,0.45),Speed=NR(0,0),LockedToPart=true,EmitCount=1},
	{class="ParticleEmitter",name="Burst",Texture="VX_burstFlip",FlipbookLayout="Grid4x4",FlipbookMode="OneShot",Color=GOLD,LightEmission=1,Size=NS{{0,3},{1,7}},Lifetime=NR(0.35,0.35),Speed=NR(0,0),Rotation=NR(0,360),LockedToPart=true,EmitCount=1},
	{class="PointLight",name="Light",Color=C(255,190,70),Brightness=6,Range=18,life=0.5},
} }

-- 3) LayerClear v2: ANTICIPATION (0.5 s implosion: sparks sucked in, ring closing, core charging),
--    then the BOOM (white sphere, hex forcefield shell, double ring wave, rays, streaks, stars, confetti),
--    then LINGER (glints and dust hanging in the air). Scale 2-4 on the 60-stud present.
P.LayerClear = { kind = "burst", note = "Big moment, 2.6 s. 0-0.5 s charge, 0.5 s boom, linger to 2.6 s.", items = {
	-- charge
	{class="ParticleEmitter",name="SuckIn",Texture="RS140",Color=CS{{0,C(255,240,190)},{1,C(255,255,255)}},LightEmission=1,Size=NS{{0,0.3},{1,0.9}},Lifetime=NR(0.45,0.45),Speed=NR(30,30),Shape="Sphere",ShapeInOut="Inward",ShapeStyle="Surface",volume=V3(28,28,28),EmitCount=70},
	{class="Mesh",name="Implode",shape="Ring",Material="ForceField",Color=C(255,230,160),size0=V3(34,0.2,34),size1=V3(1,0.5,1),t0=0.9,t1=0,life=0.48,ease="Quad",dir="In"},
	{class="Mesh",name="Charge",shape="Sphere",Material="Neon",Color=C(255,240,200),size0=V3(0.5,0.5,0.5),size1=V3(3.5,3.5,3.5),t0=0.6,t1=0,life=0.5,ease="Quad",dir="In"},
	-- boom (0.5 s)
	{class="Mesh",name="Core",shape="Sphere",Material="Neon",Color=C(255,255,245),size0=V3(4,4,4),size1=V3(26,26,26),t0=0,t1=1,life=0.32,delay=0.5,KeepColor=true},
	{class="Mesh",name="Shell",shape="Sphere",Material="ForceField",texture=6048916817,Color=C(255,200,80),size0=V3(6,6,6),size1=V3(40,40,40),t0=0,t1=1,life=0.9,delay=0.5,ease="Quart"},
	{class="Mesh",name="Wave1",shape="Ring",Material="ForceField",Color=C(255,255,255),size0=V3(4,0.5,4),size1=V3(50,0.15,50),t0=0,t1=1,life=0.75,delay=0.5,ease="Quart"},
	{class="Mesh",name="Wave2",shape="Ring",Material="ForceField",Color=C(255,180,50),size0=V3(3,0.4,3),size1=V3(36,0.12,36),t0=0,t1=1,life=0.9,delay=0.62,ease="Quart"},
	{class="ParticleEmitter",name="Flash",Texture="RS281",Color=WHITE,LightEmission=1,Size=NS{{0,6},{0.3,22},{1,26}},Transparency=NS{{0,0},{1,1}},Lifetime=NR(0.25,0.25),Speed=NR(0,0),Rotation=NR(0,360),LockedToPart=true,ZOffset=3,delay=0.5,EmitCount=1,KeepColor=true},
	{class="ParticleEmitter",name="Rays",Texture="RS513",Color=CS{{0,C(255,245,190)},{1,C(255,190,80)}},LightEmission=1,Size=NS{{0,6},{0.3,20},{1,24}},Transparency=NS{{0,1},{0.1,0.15},{0.7,0.45},{1,1}},Lifetime=NR(1.8,1.8),Speed=NR(0,0),Rotation=NR(0,360),RotSpeed=NR(22,22),LockedToPart=true,ZOffset=-2,delay=0.5,EmitCount=1},
	{class="ParticleEmitter",name="Streaks",Texture="GB001",Color=HOT_GOLD,LightEmission=1,Orientation="VelocityParallel",Size=NS{{0,2},{1,0}},Squash=NS{{0,2},{1,0.5}},Lifetime=NR(0.35,0.6),Speed=NR(60,100),SpreadAngle=V2(180,180),Drag=7,delay=0.5,EmitCount=30},
	{class="ParticleEmitter",name="Stars",Texture="ST022",Color=HOT_GOLD,LightEmission=1,Size=NS{{0,0},{0.1,1.6},{0.8,1.1},{1,0}},Lifetime=NR(1.4,2.1),Speed=NR(16,34),SpreadAngle=V2(55,55),EmissionDirection="Top",Acceleration=V3(0,-18,0),Drag=1.6,Rotation=NR(0,360),RotSpeed=NR(-160,160),delay=0.52,EmitCount=30},
	{class="ParticleEmitter",name="ConfettiRed",Texture="RS433",Color=CS{{0,C(235,45,55)},{1,C(235,45,55)}},Size=NS{{0,1.3},{1,1}},Squash=FLUTTER,Lifetime=NR(1.6,2.2),Speed=NR(26,44),SpreadAngle=V2(60,60),EmissionDirection="Top",Acceleration=V3(0,-30,0),Drag=2.2,Rotation=NR(0,360),RotSpeed=NR(-420,420),delay=0.55,EmitCount=16,KeepColor=true},
	{class="ParticleEmitter",name="ConfettiGreen",Texture="RS268",Color=CS{{0,C(40,190,90)},{1,C(40,190,90)}},Size=NS{{0,1.2},{1,0.9}},Squash=FLUTTER,Lifetime=NR(1.6,2.2),Speed=NR(26,44),SpreadAngle=V2(60,60),EmissionDirection="Top",Acceleration=V3(0,-30,0),Drag=2.2,Rotation=NR(0,360),RotSpeed=NR(-420,420),delay=0.55,EmitCount=12,KeepColor=true},
	{class="ParticleEmitter",name="ConfettiGold",Texture="RS506",Color=CS{{0,C(255,205,70)},{1,C(255,205,70)}},Size=NS{{0,1.2},{1,0.9}},Squash=FLUTTER,Lifetime=NR(1.6,2.2),Speed=NR(26,44),SpreadAngle=V2(60,60),EmissionDirection="Top",Acceleration=V3(0,-30,0),Drag=2.2,Rotation=NR(0,360),RotSpeed=NR(-420,420),delay=0.55,EmitCount=12,KeepColor=true},
	{class="ParticleEmitter",name="Linger",Texture="SH026",Color=WHITE,LightEmission=1,Size=NS{{0,0},{0.2,1.8},{0.5,0.6},{0.7,1.5},{1,0}},Lifetime=NR(1.2,2),Speed=NR(6,16),SpreadAngle=V2(180,180),Drag=3,Rotation=NR(0,360),RotSpeed=NR(-60,60),delay=0.6,EmitCount=16,KeepColor=true},
	{class="PointLight",name="Light",Color=C(255,225,150),Brightness=10,Range=40,life=1,delay=0.5},
} }

-- 4) RebirthAura v2: a living altar. Hex forcefield dome, breathing neon ground ring, spinning magic circle,
--    rings that RISE up the column, motes rising from the ring edge, soft pillar.
P.RebirthAura = { kind = "loop", note = "Loop on a pad. The dome and ground ring are meshes (spin/pulse), everything else particles.", items = {
	{class="Mesh",name="Dome",shape="Sphere",Material="ForceField",texture=6048916817,Color=C(80,190,255),size0=V3(12,12,12),size1=V3(12.6,12.6,12.6),t0=0.1,t1=0.25,pulse=1.6,spin=12},
	{class="Mesh",name="GroundRing",shape="Ring",Material="Neon",Color=C(90,200,255),size0=V3(10.5,0.15,10.5),size1=V3(11.2,0.15,11.2),t0=0.15,t1=0.55,offset=V3(0,0.05,0),pulse=0.9,spin=25},
	{class="ParticleEmitter",name="Circle",Texture="RS209",Color=CS{{0,C(120,215,255)},{1,C(120,215,255)}},LightEmission=1,Size=NS{{0,9.5},{1,9.5}},Transparency=NS{{0,1},{0.15,0.1},{0.85,0.1},{1,1}},Lifetime=NR(4,4),Rate=0.5,RotSpeed=NR(30,30),flat=true,LockedToPart=true},
	{class="ParticleEmitter",name="InnerRing",Texture="TG022",Color=CS{{0,C(200,240,255)},{1,C(200,240,255)}},LightEmission=1,Size=NS{{0,5},{1,5}},Transparency=NS{{0,1},{0.15,0.3},{0.85,0.3},{1,1}},Lifetime=NR(4,4),Rate=0.5,RotSpeed=NR(-45,-45),flat=true,LockedToPart=true},
	{class="ParticleEmitter",name="RisingRings",Texture="RS401",Color=CS{{0,C(160,230,255)},{1,C(60,140,255)}},LightEmission=1,Orientation="VelocityPerpendicular",EmissionDirection="Top",Size=NS{{0,7},{1,4}},Transparency=NS{{0,1},{0.15,0.35},{1,1}},Lifetime=NR(2.2,2.2),Rate=1.1,Speed=NR(5,5),LockedToPart=true},
	{class="ParticleEmitter",name="EdgeMotes",Texture="RS140",Color=CS{{0,C(200,245,255)},{1,C(80,150,255)}},LightEmission=1,Size=NS{{0,0},{0.2,0.55},{1,0}},Lifetime=NR(1.4,2.2),Rate=30,Speed=NR(4,8),EmissionDirection="Top",Shape="Cylinder",ShapeStyle="Surface",volume=V3(9,0.2,9)},
	{class="ParticleEmitter",name="Pillar",Texture="RS054",Color=CS{{0,C(150,220,255)},{1,C(150,220,255)}},LightEmission=1,Size=NS{{0,6},{1,6}},Squash=NS{{0,1.2},{1,1.2}},Transparency=NS{{0,1},{0.3,0.6},{0.7,0.6},{1,1}},Lifetime=NR(1.2,1.2),Rate=2,Speed=NR(0,0),Orientation="FacingCameraWorldUp",LockedToPart=true,ZOffset=-1},
	{class="PointLight",name="Light",Color=C(110,190,255),Brightness=2.5,Range=16},
} }

-- 5) PortalVortex v2: DEPTH. A dark core (not additive) behind the swirls, two counter-spinning swirls,
--    a plasma forcefield torus frame + neon ring, sparks sucked into the centre, lightning crackling on the rim.
P.PortalVortex = { kind = "loop", note = "Faces the attachment's Front (-Z). Dark core gives the hole depth; everything bright sits on top of it.", items = {
	{class="Mesh",name="Frame",shape="Torus",Material="ForceField",texture=5101923607,Color=C(130,90,255),size0=V3(12.5,2,12.5),t0=0,rot=CFrame.Angles(math.rad(90),0,0),spin=40},
	{class="Mesh",name="FrameGlow",shape="Ring",Material="Neon",Color=C(110,120,255),size0=V3(11,0.35,11),size1=V3(11.6,0.35,11.6),t0=0.2,t1=0.5,rot=CFrame.Angles(math.rad(90),0,0),pulse=0.7,spin=-60},
	{class="ParticleEmitter",name="Hole",Texture="RS409",Color=CS{{0,C(10,0,30)},{1,C(10,0,30)}},LightEmission=0,LightInfluence=0,Size=NS{{0,8.5},{1,8.5}},Transparency=NS{{0,1},{0.2,0.15},{0.8,0.15},{1,1}},Lifetime=NR(2,2),Rate=1,Speed=NR(0.001,0.001),EmissionDirection="Front",Orientation="VelocityPerpendicular",LockedToPart=true,ZOffset=-1,KeepColor=true},
	{class="ParticleEmitter",name="SwirlBack",Texture="RG039",Color=CS{{0,C(110,50,255)},{1,C(40,120,255)}},LightEmission=1,Size=NS{{0,9},{1,9}},Transparency=NS{{0,1},{0.25,0.3},{0.75,0.3},{1,1}},Lifetime=NR(2,2),Rate=0.8,Speed=NR(0.001,0.001),EmissionDirection="Front",Orientation="VelocityPerpendicular",RotSpeed=NR(-90,-90),Rotation=NR(0,360),LockedToPart=true},
	{class="ParticleEmitter",name="SwirlMid",Texture="RG014",Color=CS{{0,C(200,120,255)},{1,C(200,120,255)}},LightEmission=1,Size=NS{{0,7.5},{1,6}},Transparency=NS{{0,1},{0.3,0.5},{0.7,0.5},{1,1}},Lifetime=NR(1.6,1.6),Rate=0.8,Speed=NR(0.001,0.001),EmissionDirection="Front",Orientation="VelocityPerpendicular",RotSpeed=NR(150,150),Rotation=NR(0,360),LockedToPart=true,ZOffset=0.3},
	{class="ParticleEmitter",name="SwirlCore",Texture="RG012",Color=CS{{0,C(110,190,255)},{1,C(110,190,255)}},LightEmission=1,Size=NS{{0,5},{1,2.5}},Transparency=NS{{0,1},{0.3,0.35},{0.7,0.35},{1,1}},Lifetime=NR(1.2,1.2),Rate=1,Speed=NR(0.001,0.001),EmissionDirection="Front",Orientation="VelocityPerpendicular",RotSpeed=NR(-280,-280),Rotation=NR(0,360),LockedToPart=true,ZOffset=0.6},
	{class="ParticleEmitter",name="SuckIn",Texture="RS140",Color=CS{{0,C(220,240,255)},{1,C(150,120,255)}},LightEmission=1,Size=NS{{0,0.7},{1,0.1}},Lifetime=NR(0.45,0.45),Rate=40,Speed=NR(12,12),Shape="Sphere",ShapeInOut="Inward",ShapeStyle="Surface",volume=V3(11,11,11)},
	{class="ParticleEmitter",name="Crackle",Texture="RS166",Color=CS{{0,C(190,210,255)},{1,C(190,210,255)}},LightEmission=1,Size=NS{{0,3},{1,3}},Lifetime=NR(0.08,0.14),Rate=6,Speed=NR(0,0),Rotation=NR(0,360),Shape="Sphere",ShapeStyle="Surface",volume=V3(11,11,1)},
	{class="PointLight",name="Light",Color=C(130,130,255),Brightness=3,Range=20},
} }

-- 6) Bright-floor variants (tested 2026-11-08 on bright yellow floors): additive layers wash out over them,
--    so ground layers use a Neon mesh ring and LightEmission <= 0.6.
-- BoostPad: loop on a 7-stud floor pad. Chevrons rising, breathing neon ring, motes from the edge. Recolour via opts.color.
P.BoostPad = { kind = "loop", note = "Speed pad on the floor (7 studs). Green by default; ground ring is a mesh so it reads on yellow floors.", items = {
	{class="Mesh",name="GroundRing",shape="Ring",Material="Neon",Color=C(70,255,140),size0=V3(6.2,0.12,6.2),size1=V3(6.8,0.12,6.8),t0=0.1,t1=0.45,offset=V3(0,0.08,0),pulse=0.6,spin=40},
	{class="ParticleEmitter",name="Chevrons",Texture="RS051",Color=CS{{0,C(150,255,190)},{1,C(40,220,110)}},LightEmission=0.6,Orientation="FacingCameraWorldUp",EmissionDirection="Top",Size=NS{{0,1.6},{1,1.2}},Transparency=NS{{0,1},{0.2,0.15},{1,1}},Lifetime=NR(0.7,0.7),Rate=3,Speed=NR(7,7),LockedToPart=true},
	{class="ParticleEmitter",name="EdgeMotes",Texture="RS140",Color=CS{{0,C(200,255,220)},{1,C(60,230,120)}},LightEmission=0.5,Size=NS{{0,0},{0.2,0.4},{1,0}},Lifetime=NR(0.6,1),Rate=14,Speed=NR(5,9),EmissionDirection="Top",Shape="Cylinder",ShapeStyle="Surface",volume=V3(6,0.2,6)},
	{class="PointLight",name="Light",Color=C(80,255,140),Brightness=1.2,Range=10},
} }
-- BoostBurst: one-shot on the player who stepped on a pad (short, spammy-safe: 0.5 s).
P.BoostBurst = { kind = "burst", note = "Player got a speed boost. Ring wave on the ground + streaks + flash. 0.5 s. Play on the HumanoidRootPart.", items = {
	{class="Mesh",name="Wave",shape="Ring",Material="ForceField",Color=C(90,255,150),size0=V3(3,0.3,3),size1=V3(14,0.1,14),t0=0,t1=1,life=0.4,ease="Quart",offset=V3(0,-2.6,0)},
	{class="ParticleEmitter",name="Streaks",Texture="GB001",Color=CS{{0,C(220,255,230)},{1,C(60,230,120)}},LightEmission=1,Orientation="VelocityParallel",Size=NS{{0,0.7},{1,0}},Squash=NS{{0,2},{1,0.5}},Lifetime=NR(0.2,0.35),Speed=NR(30,50),SpreadAngle=V2(180,30),Drag=8,EmitCount=12},
	{class="ParticleEmitter",name="Flash",Texture="RS140",Color=CS{{0,C(220,255,230)},{1,C(80,255,150)}},LightEmission=1,Size=NS{{0,3},{1,6}},Transparency=NS{{0,0.2},{1,1}},Lifetime=NR(0.18,0.18),Speed=NR(0,0),LockedToPart=true,EmitCount=1},
	{class="PointLight",name="Light",Color=C(90,255,150),Brightness=4,Range=12,life=0.3},
} }
-- TrapSnap: a bear trap closes. Grey dust ring on the floor + metal sparks + small flash.
P.TrapSnap = { kind = "burst", note = "Bear trap snaps shut on a player. Dust ring + sparks + flash, 0.6 s. Play at the trap position.", items = {
	{class="ParticleEmitter",name="DustRing",Texture="RS102",Color=CS{{0,C(150,140,125)},{1,C(110,100,90)}},LightEmission=0,Size=NS{{0,2},{1,8}},Transparency=NS{{0,0.3},{1,1}},Lifetime=NR(0.5,0.6),RotSpeed=NR(-40,40),flat=true,EmitCount=1,KeepColor=true},
	{class="ParticleEmitter",name="Sparks",Texture="GB001",Color=HOT_GOLD,LightEmission=1,Orientation="VelocityParallel",Size=NS{{0,0.5},{1,0}},Squash=NS{{0,1.5},{1,0.5}},Lifetime=NR(0.15,0.3),Speed=NR(20,35),SpreadAngle=V2(70,70),EmissionDirection="Top",Acceleration=V3(0,-40,0),Drag=6,EmitCount=10},
	{class="ParticleEmitter",name="Flash",Texture="SH015",Color=WHITE,LightEmission=1,Size=NS{{0,0},{0.25,4},{1,0}},Lifetime=NR(0.14,0.14),Speed=NR(0,0),LockedToPart=true,EmitCount=1,KeepColor=true},
	{class="PointLight",name="Light",Color=C(255,220,170),Brightness=3,Range=10,life=0.2},
} }

return P
```
