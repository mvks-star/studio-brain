---
type: source
tags: [snapshot, roblox-vfx]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-vfx/reference/recipes.md"
---
> Снимок `rstudio-skills/roblox-vfx/reference/recipes.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-vfx]] · Репозиторий: [[rstudio-skills]]

# Recipes

All numbers are for a ~5-stud character. Scale with `opts.scale`.

## Building blocks (one emitter each)

| Block | Texture | Key settings |
|---|---|---|
| Flash | RS281 / VX-flash | Lifetime 0.1–0.2, Size grows 2→7, Speed 0, LightEmission 1, EmitCount 1 |
| Flat shock ring | RG001 / RG017 / RG009 | `flat = true`, Size 1→9 (or 2→22 big), Lifetime 0.35–0.6, transparency 0→1 |
| Billboard ring pop | VX-ringFlip (Grid4x4 OneShot) | Size GROW5 curve, Lifetime 0.54 (from VFX/CashClaimed) |
| Sparks | VX-sparkStreak / SH016 | Speed 6–34, SpreadAngle 180–360, Drag 6–8, Size 0→peak→0 |
| Falling bits | RS433, RS268 (paper), XO001 (coins) | EmissionDirection Top, SpreadAngle 35–70, Speed 16–34, Acceleration (0,-55..-80,0) |
| Rising stars | ST022 | Speed 10–26, small negative gravity, RotSpeed ±120 |
| Spinning vortex | RG012 / RG039 | Speed 0, RotSpeed ±90..260, Lifetime 1–2. Billboard or VelocityPerpendicular emitted Front for a wall portal |
| Magic circle (ground) | RS209 / RS197 / RS273 | `flat = true`, constant Size, long Lifetime (4), RotSpeed 30, fade in/out ends |
| Light pillar | RS054 | Orientation FacingCameraWorldUp, Speed 0, transparency ~0.55 |
| Motes | RS140 | Rate 15–25, Speed 3–6, Size 0→0.5→0 |
| Light | PointLight | Burst: VFX.play fades its Brightness to 0 in 0.3 s |

## The 5 test effects (Unwrap the Present, stage in lobby `workspace.VFXTest`, y≈205)

1. **GiftBurst** (tear a piece of paper): Flash RS281 + flat ring RG001 + 14 red paper bits RS433 + 8 gold RS268 +
   6 glints SH016. Recolour the paper per layer.
2. **CoinSell** (Shredder sell): 18 gold XO001 coins thrown up with gravity + glints SH020 + gold flat ring RG009 +
   flipbook pop VX-burstFlip + warm PointLight.
3. **LayerClear** (a layer is done): rotating sunburst RS513 behind, white vortex RG012, double flat shockwave
   (RG017 white, RG009 gold delayed 0.15 s), 26 rising gold stars ST022, glints SH026, big light. Use scale 2–4.
4. **RebirthAura** (loop on a pad): flat magic circle RS209 + inner ring TG022 counter-rotating, rising motes RS140,
   light pillar RS054, light. Pad = `VFX.hologram(part, "HexGrid", cyan, Cylinder)`.
5. **PortalVortex** (loop on a portal door, faces -Z): back swirl RG039, core swirl RG012, spiky rim RG015, sparks
   RS140. First version blew out to white (3 layers × Rate 2–3); fixed with Rate ≤ 1, transparency ≥ 0.35, deeper blues.

## Beams

`VFX.beam(a0, a1, "<name>")`; names in `VFXPresets.Beams` (strip textures from Effects Kit). Good ones:
Chevron / ChevronReverse (conveyor, direction), LightningBolt, LightningHelix, LaserWide, LaserSoft, ThinGlow (laser core),
Heartbeat (ECG), HazardStripes, WaterRibbon, Shimmer, SpeedLines, SineWave. Set `TextureSpeed` to scroll,
`TextureLength` for repeat, `CurveSize0/1` to bend, `FaceCamera = true` for round looking beams.

## Water (WaterFall folder)

- `VFX.waterfall(topAttachment, bottomAttachment, width)`: two beams (blue body + shimmer, CurveSize 13/-3) + foam at the bottom.
- **Current**: Shimmer beam, width 15, lying flat between two invisible parts on the water.
- **WaveSpot**: ripple rings growing on a surface (VelocityPerpendicular, TimeScale 0.3).
- **WaterSurface**: Glass part (T 0.75) + Texture 6126332496 (28-stud tiles, T 0.95); scroll OffsetStudsU/V.

## Holograms (Effects Kit ForceField parts)

Part `Material = ForceField` + a `SpecialMesh` with `TextureId` = pattern: the engine scrolls and glows the texture,
tinted by `part.Color`. No particles, no scripts. Patterns: TunnelSquares, PlasmaNoise, CheckerShift, HexTiles,
HexGrid, HexGradient. MeshType Brick / Cylinder / Sphere keeps the shape. Good for shields, upgrade pads,
locked doors, rebirth domes.

## Tycoon bursts (VFX folder)

`CashClaimed` (green) and `Upgrade` (orange): 6–8 one-shot emitters on one attachment, flipbook rings + flash + sparks
+ glow disc (+ 30 confetti). Recolour with `{ color = ... }` for gems, keys, etc.
