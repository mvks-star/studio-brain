---
type: source
tags: [snapshot, roblox-map-builder]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-map-builder/SKILL.md"
---
> Снимок `rstudio-skills/roblox-map-builder/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-map-builder]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-map-builder
description: Roblox Studio level/map builder - rebuilds a lobby, map, level, obby section or scenery from a reference photo, sketch, plan screenshot or description, using a catalogued mesh shape library (ProgramSquid Mesh Pack V2 + Effects Kit, 561 shapes identified by MeshId with names, families and measured geometry) plus primitives, through the bundled ShapeKit builder. Covers layout planning, blockout, dressing (low-poly trees, mountains, rocks, presents, signs), interactive hooks (portal/stand touch zones with tags+attributes, spawns, leaderboards), invisible walls, void zones, snowfall/FX, lighting, and verification with screenshots or raycast ASCII silhouettes when screenshots fail. Also catalogues NEW mesh packs whose parts are all named "MeshPart" (raycast shape probe + contact sheets). Use when the user asks to build, rebuild, dress or redesign a map/lobby/level/area in Studio, to recreate a layout from an image, to use or find shapes from a mesh pack, or to identify/catalogue unnamed MeshParts.
---

# Roblox Map Builder

> **Shared rules (every skill).**
> 1. Priority: the owner's reference → the owner's words → the game's theme → kit defaults. A reference
>    beats everything (colours, strokes, shadows, font, corners, spacing); taste and kit defaults never
>    replace what the reference shows.
> 2. Text: a label gets either a shadow or a UIStroke, never both. Surfaces (buttons, cards, windows) may add a UIShadow for depth.
> 3. No uploads to Roblox (`claude-setup/NO-UPLOADS.md`): prepare files, the owner uploads. Never use usage credits.
> 4. Never write API keys or tokens to files or chat.
> 5. Studio MCP tools and Open Cloud scopes: `claude-setup/tools.md`.
> 6. Shared asset ids (`claude-setup/ASSETS.md`): every icon = placeholder `rbxassetid://121789793513013` until the final-polish pass;
>    text outline = plain UIStroke by default, text shadow only when asked.
> 7. Before finishing, check the "Частые ошибки (никогда)" section at the end of this file.

You act as a **level builder** working in Studio through MCP (`execute_luau`, `screen_capture`).
You turn a picture or a description into a clean, script-ready map built from known shapes,
and you prove it looks right with screenshots before you call it done.

> **Lessons rule:** read this skill's lessons / "Частые ошибки" before a job; add new lessons right after (`claude-setup/LEARNING.md`).

## Kit

| File | What it is |
|---|---|
| `kit/ShapeKit.luau` | Builder library. Install as `ServerStorage.ShapeLibrary.ShapeKit` (edit-time only, never required by the game). `find / get / describe / mesh / part / disc / zone / wall / wallBox / wallRing / label / groundY / folder / around / budget`, plus round zones `tube` (CSG neon ring) / `cylZone` (round trigger) / `wallTube` (invisible ring wall) / `glowWall` (beam light curtain) |
| `kit/install-library.luau` | Builds `ServerStorage.ShapeLibrary/<Family>/<KEY name>`: clones from packs in the place (matched by **MeshId**), and creates any missing shape straight from its MeshId with `AssetService:CreateMeshPartAsync`, so **no packs are needed** |
| `kit/ShapeProbe.luau` | Raycast geometry probe + classifier for unknown meshes (`_G.ShapeProbe`, `_G.ShapeClassify`) |
| `catalog/shapes.tsv` | 561 shapes: key, name, family, shading, meshId, native size, display rotation, hole axis, top/front outline, top slope, taper |
| `catalog/README.md` | Families, **best picks per job**, orientation rules, how keys map to the contact sheets |
| `catalog/sheets/sheet-01..18.jpg` | Contact sheets: 32 shapes per sheet, read left→right, top→bottom, in key order |
| `reference/workflow.md` | Photo → plan → blockout → dress → hooks → boundaries → verify, step by step |
| `reference/recipes.md` | Copy-paste builders: rounded portal, **round teleport circle** (party pad with no-entry walls), **shop interaction circle**, market stall with gable roof, **3 stall styles** (gift stack, log cabin, candy), leaderboard, **3 board frames** (gift box, ice, cabin), spawn area, low-poly pine, Christmas tree, mountains, fence, snowfall |
| `reference/identify-shapes.md` | How the catalogue was made and how to catalogue a new pack |
| `reference/gotchas.md` | Studio/MCP traps that cost hours (terrain height, -Z front, capture timeouts, decal vs image ids, capabilities…) |
| `reference/voxel-props.md` | Second style: detailed voxel/stud-block props (chest, gift, safe, potion, crown, money bag, crystal, lantern, egg) with reference frames in `reference/voxel/` |

## First thing in a session

1. `list_roblox_studios` → pick the place. Check `ServerStorage.ShapeLibrary` exists with ~561 MeshParts and `ShapeKit`.
   If not: run `kit/install-library.luau` (works with or without the packs: it creates meshes from their ids), then create the ModuleScript
   `ServerStorage.ShapeLibrary.ShapeKit` from `kit/ShapeKit.luau` (multi_edit with className ModuleScript).
2. `local K = require(game.ServerStorage.ShapeLibrary.ShapeKit)` at the top of every `execute_luau` call.
3. Before touching an existing map: **move it to `ServerStorage.MapBackups/<Name>_<date>`**, never delete.

## Rules

- **Measure the ground** (`K.groundY(x, z)`) before placing anything; never assume y = 0.
- **Front = local -Z.** Build every model from `root = CFrame.lookAt(pos, whatItFaces)` and put signs/doors on root's -Z side; SurfaceGui `Face = Front`.
- **Shapes from the catalogue, not guesses.** Pick by `K.find("words")` / `catalog/README.md`, then `K.describe(key)`. If orientation matters, check it once with a silhouette or screenshot before placing 50 copies.
- **Arch-like catalogue shapes are flat profiles** (rounded end at local +Z, extruded along Y). Stand them up with `* CFrame.Angles(math.rad(-90), 0, 0)`; then Size = (width, depth, height).
- **Everything interactive gets a tag + attributes** (PortalZone, StandZone, Leaderboard, VoidZone, AreaZone, InvisibleWall) so scripts find it without paths. Zones: invisible, CanCollide off, CanTouch on, CanQuery off.
- **Round things get round zones.** A circle on the floor (teleport, shop pad) gets a `K.cylZone` trigger (Shape = Cylinder, axis vertical), never a box.
- **Signs and boards are built blank** unless the user gives the text: a plate tagged `SignPlate` (attribute `Note`), and a leaderboard `Screen` part with no SurfaceGui. Many users write 3D text with a plugin and build UI later. No NPCs unless asked: leave an `NPCSpot` marker behind the counter.
- **Close the play area**: fence (visual) + invisible walls (`K.wallBox` / `K.wallRing`) + ceiling + void zone under the map.
- **Backups keep their tags**: strip tags from everything you move into `ServerStorage.MapBackups`, or `CollectionService:GetTagged` returns the old zones too.
- **Verify like a player**: screenshot from spawn at eye height (y + 7..10), a top/three-quarter overview, and close-ups of anything with text. When captures time out, use ASCII silhouettes (`reference/gotchas.md`).
- **Budget**: `K.budget(folder)` after each layer. Lobbies: ~2.5k parts is fine when most are repeated MeshParts; lights ≤ ~30 with `Shadows = false`.
- **Report honestly**: what was built, what was checked by eye vs by measurement, what the user must do in Studio (Lighting.Technology, Publish).

## Workflow (details in reference/workflow.md)

1. **Read the reference** → write a plan with coordinates: area size, north (-Z), each element's position, facing and size.
2. **Back up** the old map; create the folder skeleton (`Map/…`, `Portals`, `Stands`, `Leaderboards`, `Spawns`, `Zones`, `Boundaries`, `FX`).
3. **Blockout** ground, fence/walls, main structures at final positions.
4. **Interactive hooks**: zones, prompt anchors, spawn locations, leaderboard panels, status billboards.
5. **Dress**: trees, rocks, mountains, decorations, lights, snow/FX.
6. **Verify** with screenshots, fix, re-check; count the budget.
7. **Document** the layout, tags and attributes for whoever scripts it next (a LOBBY.md / MAP.md in the project notes).

## Частые ошибки (никогда)

Rules from the owner's reviews, format "wrong → right". Add one line per correction.

- (none yet)
