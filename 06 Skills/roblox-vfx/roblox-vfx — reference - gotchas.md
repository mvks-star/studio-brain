---
type: source
tags: [snapshot, roblox-vfx]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-vfx/reference/gotchas.md"
---
> Снимок `rstudio-skills/roblox-vfx/reference/gotchas.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-vfx]] · Репозиторий: [[rstudio-skills]]

# Gotchas

- **Color multiplies the texture.** The VX confetti flipbook is already green: tinting it red gave dark brown.
  Recolour only white textures; for coloured ones (FX fire, RS165, RS219 leaves) keep Color near white.
- **Opaque black backgrounds** (WS*, many RS marked `*` in the catalogue): only LightEmission = 1 hides the black.
- **Shaded textures** (OR bubbles, XO spheres) look washed out with LightEmission 1: use 0–0.2.
- **Additive stacking**: overlapping LightEmission 1 particles go white fast. Portal v1 (3 swirls, Rate 2–3) was a white
  ball; Rate ≤ 1 per layer + transparency 0.35–0.5 + saturated colours fixed it.
- **Flat on the ground**: `Orientation = VelocityPerpendicular` + EmissionDirection Top + Speed 0.001. Speed exactly 0
  has no velocity direction; keep 0.001. For a vertical (wall) disc emit `Front`.
- **Shape only works when the emitter's parent is a BasePart**, not an Attachment. VFXKit puts emitters on attachments,
  so use SpreadAngle for spread, or parent that one emitter to the part.
- **Edit-mode previews**: `:Emit()` runs in Studio edit, but a burst lasts < 1 s and `screen_capture` takes longer,
  so the frame is empty. Preview bursts as loops (`Rate = EmitCount * 1.5, Enabled = true`) and capture **twice**
  (the first capture after a change is often missing the newest particles).
- `require` caches per session: after updating a module, require a `:Clone()`.
- Texture strings: the Effects Kit had `"6422188442'"` (stray quote) → texture never loaded. Always `rbxassetid://<digits>`.
- Missing/moderated textures show a grey "image" placeholder: RS011, RS176, RS446.
- `SpreadAngle = (360, -360)` in the VFX folder means all directions; `(-360, 360)` too.
- Debris cleanup: VFX.play removes the holder after the longest Lifetime (÷ TimeScale) + Delay + 0.5 s.
- Keep test stages away from the map: the first stage at ground level (z = 110) was inside the lobby's forest.
- ParticleEmitter `Brightness` > 1 only matters with LightEmission > 0; the VFX folder uses Brightness 2–7 for punch.

## Learned while making the v2 effects (2026-11-05)

- **Neon ring meshes become solid slabs when scaled big** (band width scales with size): a 46-stud gold Neon ring was a
  flat yellow disc. Big waves use `Material = ForceField` (soft glowing edges) and stay ≤ 50 studs.
- **Squash > 0 makes a sprite taller and thinner; < 0 flatter and wider.** Coin flip = negative (-1.1); +2.6 turned coins
  into gold grass spikes. Paper flutter swings both ways (+1.6 / -0.8).
- **Textures that touch their image edges get clipped** into hard wedges when big (RS481 at size 9). Use soft-edged
  glints (SH015, SH016) for big flashes.
- **Freeze-frame previews**: `VFX.build` + `VFX.emit` (not `play`, whose Debris cleanup removes it), then after t seconds
  set every emitter's `TimeScale = 0`. The burst stays frozen at that moment for screenshots.
- Edit-mode test loops: spawn the loop in a task guarded by a run id (`_G.VTrun`) so a new run stops the old one.
- `VFXKit.Meshes` (Ring = SQ102 13643728203, Torus = SQ105 13643727368): copy from ShapeLibrary or create with
  `AssetService:CreateMeshPartAsync`.

## Learned on the Unwrap lobby round zones (2026-11-07)

- **Beam orientation (FaceCamera = false)**: the beam's normal is the attachments' SecondaryAxis (Y). A vertical beam
  between two default (Y-up) attachments is edge-on and renders nothing. Set `CFrame.fromMatrix(pos, tangent, normal)`.
- **Additive over white = nothing**: LightEmission 1 beams/particles disappear over snow or any white floor. Use
  LightEmission 0 there (or put a darker floor disc under the effect, as the teleport circles do).
- **Light curtain around a circle** (zone walls): n untextured beams, width = chord, transparency t0 → 1 upwards
  (0.45 for teleports, 0.5 for shop circles). `K.glowWall` in roblox-map-builder's ShapeKit builds it.
- Flat RS209 magic circle + RS401 rising rings + RS140 motes + SH016 sparkles on a darker floor disc, with a PointLight
  that lights the snow around it: the "teleport/shop circle" look. Static emitters need no script.
