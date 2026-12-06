---
type: source
tags: [snapshot, roblox-map-builder]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-map-builder/reference/gotchas.md"
---
> Снимок `rstudio-skills/roblox-map-builder/reference/gotchas.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-map-builder]] · Репозиторий: [[rstudio-skills]]

# Gotchas (each one cost real time)

## Coordinates and orientation

- **Smooth terrain's surface isn't where you filled it.** `FillBlock` with top at y = 0 gave a surface
  at **y = 2** (voxel rounding). Ground parts placed at y ≈ 0 were buried. Always `K.groundY(x, z)`.
- **Front = -Z.** `CFrame.lookAt(pos, target)` points -Z at the target. SurfaceGui `Face = Front` is the -Z
  face. Build models so the viewer side is root's -Z.
- Part `Shape = Cylinder` has its round axis along **X**; a flat disc needs `* CFrame.Angles(0, 0, math.rad(90))`
  (`K.disc` does it). SpawnLocation is a Part subclass: it can be a cylinder.
- Pack meshes keep the rotation of the pack's display board (`displayRot`, mostly yaw 180). The catalogue's
  "rises to +Z" etc. are in the mesh's **own** axes at identity rotation, which is what `K.mesh` gives you.
- Flat profile shapes (arches, tombstones, half rings) lie in XZ: stand them up with `Angles(-90°, 0, 0)`.
- Hills at radius r reach into a square play area's corners: fence and walls in a circle, or keep hills farther out.

## Studio / MCP

- `Lighting.Technology` can't be read or written from execute_luau ("lacking capability RobloxScript"):
  the user sets it by hand.
- `screen_capture` sometimes returns a **black frame** or **times out** (viewport hidden, heavy scene,
  thousands of lab meshes). Retry once; then delete heavy temporary content; then fall back to
  **ASCII silhouettes**:

  ```lua
  -- world-space front silhouette of a model: rays along -Z through a grid, one char per hit part
  local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = {model}
  for row = 26, 0, -1 do
  	local line = {}
  	for col = -10, 10 do
  		local hit = workspace:Raycast(Vector3.new(cx + col * 0.8, gy + row, cz + 20), Vector3.new(0, 0, -40), rp)
  		line[#line + 1] = hit and hit.Instance.Name:sub(1, 1) or "."
  	end
  	print(table.concat(line))
  end
  ```
- A Studio disconnect mid-session usually leaves the place intact (in-memory state survived here), but
  nothing is saved until the user publishes or saves: say so.
- SurfaceGui text can render a beat late: a blank sign in one capture is often fine in the next.
  BillboardGui with `AlwaysOnTop` didn't show in captures; SurfaceGui did.
- `require` caches a ModuleScript per session: after editing ShapeKit, re-create it or clone before requiring.
- `execute_luau` return text is limited: export big tables in chunks of ~150 rows.
- Shell heredocs in the Bash tool broke on `∩ Π ^` characters: keep names ASCII.

## Assets

- **Decal id ≠ image id.** `insert_asset` of a Decal gives `Texture = rbxassetid://<decalId>`, which doesn't
  render on a ParticleEmitter. The image id is usually decalId - 1; confirm with
  `https://economy.roblox.com/v2/assets/<id>/details` (AssetTypeId 1 = Image).
- Some "snowflake" images have an opaque square background: test one in a capture before using it.
  `rbxassetid://242109931` is a soft round flake that works.
- `SpecialMesh` FileMesh `rbxassetid://1033714` is a clean cone (Scale = (w/2, h, w/2)) if no pack is around.
- `EditableMesh` can't load meshes owned by other creators: identify shapes by raycasts + screenshots.

## Look

- Neon + Bloom washes pastel colours to white: use deep, saturated colours for glowing doors/rings.
- Low gable roofs (ramp height < half the depth) read as flat under snow: use height ≥ half the depth
  and give the snow layer the same ramp shape, offset up ~0.5.
- Mountains from boulder meshes: grey Slate rock + the same mesh in white at ~70% size raised ~24% = snow cap.
- Keep lights few and `Shadows = false`; a lobby with 13 PointLights and Future lighting is fine.
- **Rounded-cube meshes (SQ219–SQ221) look like pillows at large sizes**: the bevel scales with the part.
  For anything bigger than ~15 studs that should read as a crisp box (a giant present), use a plain Part.
- **Ring meshes scale their band width with the ring**: SQ102/SQ103 at 100+ studs become ~10-stud-wide
  bands. For thin stripes on a big rug, use a darker ring colour or many small parts; for train rails,
  build the circle from short straight segments (72 per ring is smooth).
- When you build window/trim parts with a helper CFrame whose X axis runs along the wall, don't add an
  extra 90° turn: check `part.CFrame.RightVector` against the wall direction on the first part.

## Indoor scenes (giant-room scale)

- A night sky outside plus a warm interior reads cozy: ClockTime ~20.6, OutdoorAmbient bluish (120,130,175),
  Ambient warm (150,118,98), ExposureCompensation +0.35. Main light is the fireplace (PointLight range 60,
  brightness 3, the only one with shadows). Add 4–6 hidden warm fill PointLights (range 50–60, brightness ~1).
- Log-cabin walls are cheap: full-length horizontal cylinder logs only below and above the window band,
  vertical post logs every ~40 studs, glass + mullions between the posts. A 280×220 room took ~200 parts.
- Leave one side low (a railing) so the default camera never fights a wall; close it with an invisible wall.

## Round zones and beams (Unwrap lobby v3, 2026-11-07)

- **CSG works from execute_luau**: `part:SubtractAsync({inner}, PreciseConvexDecomposition, Precise)` with both parts
  parented to workspace for the call. `K.tube` uses it for crisp neon rings (`UsePartColor = true`).
- **Beam with FaceCamera = false**: its surface NORMAL is the attachments' **SecondaryAxis (Y)**. Attachments with the
  default Y-up on a vertical beam make it edge-on (invisible). For a wall around a circle: X = tangent, Y = radial
  (`CFrame.fromMatrix(p, tangent, radial)`). On the ground (a conveyor), Y up = lies flat.
- **Additive glow vanishes over snow**: LightEmission 1 adds colour, and white + green = white. Over snow or any light
  floor use LightEmission 0 (plain alpha) for beams and big particles; keep additive for dark backgrounds.
- Beams sized to the chord (`2r·sin(π/n)`) at chord midpoints (`r·cos(π/n)`) don't overlap; the far side still shows as
  soft vertical strips through the near side, which reads as a light curtain.
- **Invisible walls around a circle**: segments as thick as the rim (ri..ro), 48 per ring, 24 high. Players stop at the
  rim from both sides and can't jump over. They carry tag `InvisibleWall`, CanQuery off, so the camera ignores them.
- `Part.Shape = Cylinder` has its axis on X: a round trigger is `Size = (h, 2r, 2r)` and `CFrame * Angles(0, 0, 90°)`
  (`K.cylZone`). `GetPartsInPart` respects the cylinder shape.
- **Moving a map into MapBackups keeps its CollectionService tags**: `GetTagged("StandZone")` returned 12 instead of 3.
  Strip tags from backups.
- A SpawnLocation can be invisible and non-colliding: players still spawn on its top, spread over its area.
- **Use the user's own VFX template when they give one** (e.g. a zone part + VFX part dropped in Workspace): keep it as
  `ServerStorage.ZoneTemplates.<Name>`, clone, `Model:ScaleTo(k)` (scales emitters, beams and attachments too).
- **`Model:PivotTo(cf)` replaces the rotation**: a flat disc whose pivot had Orientation (0, 170, -90) stood up on edge
  after `PivotTo(groundCF)`. Pivot to `CFrame.new(pos) * <the template's original rotation>`.
- `screen_capture` can return only black frames for a whole Studio session (viewport hidden). Verify by numbers
  (positions, `CFrame.RightVector` of cylinders = their axis) and say the look is unchecked.
