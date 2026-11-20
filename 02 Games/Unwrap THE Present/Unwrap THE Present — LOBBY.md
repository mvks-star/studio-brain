---
type: source
tags: [snapshot, unwrap-the-present]
status: snapshot
updated: 2026-11-20
source: "r-projects/Unwrap-the-Present/LOBBY.md"
---
> Снимок `r-projects/Unwrap-the-Present/LOBBY.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Unwrap THE Present]] · Репозиторий: [[r-projects]]

# Lobby place: what's built

> **v3, 2026-11-07.** The v2 square lobby (2026-11-05) with its interactive pieces replaced:
> - 4 identical **round green teleports** instead of the arch portals (no game-mode split);
> - **1 spawn area** instead of 5 spawn pads;
> - **3 leaderboard styles** and **3 stand styles** side by side, so you can pick one of each.
>
> Place 129071034452318, universe 10774699261, group HyperVisor Studio.
> **Visuals, geometry and zones only. No scripts yet.** Built with the `roblox-map-builder` skill
> (rstudio-skills) from the catalogued mesh packs; the round-zone helpers are `K.tube / cylZone / wallTube / glowWall`.
> Backups in `ServerStorage.MapBackups`:
> - `Lobby_v1_2026-11-04`: the first round lobby;
> - `Lobby_v2_parts_2026-11-07`: the arch portals, 4 stalls, 3 old boards, 5 spawn pads and your square `Teleport`
>   model (`UserTeleports_square`, with its `PartyLeader` and `TeleportInfo` billboards).
>
> Tags were stripped from the backups so `GetTagged` only finds the live lobby.

## Waiting on you

- [ ] **Pick a leaderboard style**: GiftBox (left), Ice (middle) or Cabin (right). Then all 3 boards get that frame.
- [ ] **Pick a stand style**: Gifts (south of the teleports), LogCabin (middle) or Candy (near the spawn). Then all stands
  get it, or keep a mix.
- [ ] Write the sign text with your 3D-text plugin: every `SignPlate` (3 stand signs + 3 board title plates) is blank on purpose.
- [ ] Place the NPCs: each stand has an `NPCSpot` marker behind the counter, facing the customer.
- [ ] Set **Lighting → Technology = Future**, then **Publish** (not saved until you do).

## Layout (top view, north = −Z, units = studs, ground surface y ≈ 2)

```
                 fence (x ±70, z ±52) + invisible walls 2 studs outside + ceiling at +80
   ┌──────────────────────────────────────────────────────────────┐
   │      ◯ TP1       ◯ TP2       ◯ TP3       ◯ TP4    (z = -34)   │
   │     x=-30       x=-10       x=10        x=30   green, r 7.2   │
   │ [Gifts]  ◉ (z=-18)                                            │
   │                                                       🎄 tree │
   │ [LogCabin] ◉ (z=4)          open centre              (52,-2) │
   │ stands: back at x≈-62, gold circles at x≈-46.5                │
   │ [Candy]  ◉ (z=26)      ▭ spawn area 16×10 at (0, 26)          │
   │      GiftBox board     Ice board       Cabin board (z = 46)   │
   └──────────────────────────────────────────────────────────────┘
   pine forest: 4 bands 7–34 studs outside the fence · snowy rock mountains at r 150–195
```

## Hierarchy

```
Workspace.Lobby   (attributes: PlaceRole, Layout, GroundY, HalfX = 70, HalfZ = 52)
  Map/Ground (empty: terrain snow), Map/Fence, Map/Trees (242 pines), Map/Mountains (18), Map/ChristmasTree, Map/Decor
  Teleports/Teleport_1..4
      Rim (CSG neon tube, ro 7.2 / ri 6.4 / h 1.4), Floor, GlowWall (32 beams), FX (emitters + PointLight),
      InvisibleWalls (48 segments, 24 high), Hitbox, InsideZone, InsidePoint, LeavePoint, StatusAnchor
  Stands/Stand_Gifts | Stand_LogCabin | Stand_Candy
      the building parts, Sign (blank), PromptAnchor, NPCSpot, InteractCircle (Rim, Floor, GlowWall, FX), Zone
  Leaderboards/Board_GiftBox | Board_Ice | Board_Cabin
      frame parts, Screen (blank 16×12 panel), TitlePlate (blank) + TitleTrim
  Spawns/SpawnLocation (invisible 16×10 area)
  Zones/VoidZone, LobbyArea, SpawnArea (16×12×10 at the spawn), TeleportArea (was PortalArea)
  Boundaries/InvisibleWall_North|South|West|East, InvisibleCeiling
  FX/SnowfallVolume › Snow
ServerStorage.ShapeLibrary   561 catalogued meshes + ShapeKit (editor tool, not used at runtime)
ServerStorage.ShapePacks     the original ProgramSquidMeshPackV2 and Effects Kit
ServerStorage.MapBackups     Lobby_v1_2026-11-04, Lobby_v2_parts_2026-11-07
```

## Zone look (2026-11-07, second pass)

The neon rings were rejected. Every teleport and stand circle now uses **your zone**: `VipPart` (gold translucent disc)
+ `Vip_VFX` (rune circle, wind swirl, sparkles, coins, beams). The template is `ServerStorage.ZoneTemplates.GoldZone`.
- Each copy is a `ZoneVisual` model inside the teleport or stand.
- To place one: clone it, `ScaleTo(diameter / BaseDiameter)`, then `PivotTo(CFrame.new(groundPos + 0.12 up) * fromOrientation(0, 170°, -90°))`.
- Sizes: teleports 14.4 diameter, stands 9.
- The old neon visuals are in `MapBackups.ZoneVisuals_neon_2026-11-07`.

Invisible walls, `Hitbox` / `Zone` cylinders and the markers below are unchanged.

## Teleports (round party pads)

- All 4 are identical: green neon ring, light curtain fading upward, dark-green floor with a turning rune circle,
  rising rings, motes, sparkles and a green light.
- **Nobody can walk in or out.** Invisible walls exactly as thick as the rim (r 6.4–7.2), 24 studs high.
  Play-tested 2026-11-07: from outside a player stops at r 7.8, from inside at r 5.8, and jumping doesn't get over.
- **Planned mechanic (not scripted yet):**
  1. Touching `Hitbox` (round, r 8.5, 8 high) from outside moves the player to `InsidePoint`.
  2. Leaving the party moves them to `LeavePoint` (6 studs south of the ring).
  3. Ignore touches from players already inside: they overlap the hitbox too. Count them with `InsideZone`.
  4. `StatusAnchor` (11 studs up) is where the "0/6, touch to create a party" billboard goes.
     Your old `TeleportInfo` billboard is in the backup.

## Stands (3 design variants, no purpose yet)

| Stand | Where (root, faces +X) | Look |
|---|---|---|
| `Stand_Gifts` | (-58, -18) | Striped wrapping-paper back wall, pillars of stacked presents, a long present as the counter, a gift-box lid roof with gold ribbon and a giant bow, fairy lights |
| `Stand_LogCabin` | (-58, 4) | Close to the reference photo: log counter and back wall, blue shingle roof with snow and icicles, wooden sign on posts above the ridge, lanterns, shelves with crates and glowing jars, barrel |
| `Stand_Candy` | (-58, 26) | Gingerbread walls with icing and peppermints, candy-cane posts, chocolate-bar counter with pink frosting drips, frosted roof with gumdrops, two giant lollipops |

- Each stand has a **gold interaction circle** in front of it, about 11.5 studs from the stand's centre.
- The circle uses the teleport's look, smaller and with no walls: neon ring, light curtain, rune circle, motes and light.
- The trigger is a **cylinder** (`Zone`, r 4.6, 7 high).

## Leaderboards (3 style variants)

| Board | Where | Look |
|---|---|---|
| `Board_GiftBox` | (-36, 46) | A giant red present: gold frame and ribbon, a bow on top, polka dots, fairy lights, a gift tag, a pile of small presents |
| `Board_Ice` | (0, 46) | An ice slab with a neon cyan trim, ice pillars with crystals, a crystal crown, a neon snowflake emblem, icicles, twinkles and a cold light |
| `Board_Cabin` | (36, 46) | Log posts on stone, plank backing, an orange title plank, a red gable roof with snow, a wreath emblem, a pine garland with bulbs, 2 lanterns |

All three boards share one **`Screen`**: 16 × 12, front face, no SurfaceGui (the UI comes later). Each also has a blank title plate.

## Hooks for the scripts (tags + attributes)

| Tag | On | Attributes / children |
|---|---|---|
| `TeleportZone` | `Teleport_N.Hitbox` (cylinder) | `TeleportId` (1–4), `MaxPlayers` = 6 (DESIGN.md party size; the reference photo said 4), `Chapter` = "LivingRoom". Siblings: `InsideZone`, `InsidePoint`, `LeavePoint`, `StatusAnchor`, `InvisibleWalls` |
| `StandZone` | `Stand_*.Zone` (cylinder) | `StandId` (Stand1/2/3), `Style` (Gifts/LogCabin/Candy). Siblings: `PromptAnchor` (above the counter), `NPCSpot`, `Sign` |
| `Leaderboard` | `Board_*.Screen` | `Stat` (TopPlayers/MostPresents/TopClans), `Style`, `GuiFace` = "Front" |
| `SignPlate` | stand `Sign`s, board `TitlePlate`s | blank plates for 3D text (`Note` attribute) |
| `VoidZone` | `Zones.VoidZone` (y ≈ −43) | `Action` = "ReturnToSpawn" |
| `AreaZone` | `Zones.LobbyArea / SpawnArea / TeleportArea` | `Area` (Lobby / Spawn / Teleports) |
| `InvisibleWall` | `Boundaries.*`, every teleport's `InvisibleWalls.Wall_NN` | collides with players; camera and touch ignore it |

The Stat names on the boards are placeholders carried over from v2. Set them when the leaderboards are designed.

## Budget and graphics

- About 2,950 parts (2,410 of them MeshParts) in `Workspace.Lobby`.
  - Teleports: 228 parts, 192 of them invisible wall segments.
  - Stands: 362. Boards: 208.
- 13 PointLights (no shadows), 212 beams, about 30 particle emitters, 0 GUIs.
- `Lighting.Technology` still has to be set by hand (Future).

## Still to do

- [ ] [You] Pick the board style and the stand style (see "Waiting on you").
- [ ] [You] `LikeGoalSign` (your model) still sits at about (292, −183), outside the lobby walls: move it in or delete it.
- [ ] [Claude] Teleport touch mechanic + party billboard (PartyPadService, ARCHITECTURE §3).
- [ ] [Claude] Stand UIs, leaderboard SurfaceGuis (later, by request).
