---
type: source
tags: [snapshot, unwrap-the-present]
status: snapshot
updated: 2026-11-20
source: "r-projects/Unwrap-the-Present/RUNPLACE.md"
---
> Снимок `r-projects/Unwrap-the-Present/RUNPLACE.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Unwrap THE Present]] · Репозиторий: [[r-projects]]

# Run place "The Living Room": what's built (2026-11-05)

> Place **88796148206150** (universe 10774699261). Built from [[Unwrap THE Present — RUNPLACE-VISUAL|RUNPLACE-VISUAL.md]] and
> reference A ([refs/runplace-A-overview.webp](refs/runplace-A-overview.webp)) with the `roblox-map-builder` skill.
> **Visuals, geometry and hooks only. No scripts yet.** The present is a **preview**: PresentService will
> replace it with layer tiles.

## Layout (top view, north = −Z, floor top y = 4, room interior x ±140, z ±110)

```
 north wall (log, windows) ─ forest + mountains outside
   🎄 tree (-104,-76)                 🔥 fireplace (65, wall)      ▣ Shredder (108,-72) + coin baskets, conveyor, SellZone
   🏠 elf house (-76,-54) ElfSpawn    nutcrackers (26 / 104, -100)
   🛠 Elf Workshop (-116,-12) ShopZone
                        ╭ rug Ø124 + train track r=70 ╮          🪑 armchair (112, 4)
                        │   🎁 present 60³ at (0, 0)   │          ☕ coffee table (92, 58) TeamZone, 🛋 sofa (124, 58)
                        │   4 toy-block stairs at the  │          💡 floor lamp (128, 92)
                        ╰   corners (A/B/C, h 6–18)    ╯
   🥁 toy drum, blocks          nutcrackers (±30, 96)
   🚪 BACK TO LOBBY door (west wall, z = 92) ExitZone        doormat SPAWN (0, 94)
 south: low railing (camera side) + invisible wall + ceiling at +90
```

## Hierarchy

```
Workspace.LivingRoom   (attrs: PlaceRole = "Run", Chapter = "LivingRoom", FloorY = 4, HalfX = 140, HalfZ = 110, WallHeight = 70)
  Room/Floor (planks), Room/Walls (logs, posts, south railing), Room/Windows (glass, mullions, sills + snow)
  Present/Rug, Present/PresentPreview (Box, ribbons, snowflakes, bow; attr Preview = true), Present/PresentAnchor
  Furniture/Fireplace (stone, firebox, Flames, FireAnchor › Fire + PointLight, stockings, candles, clock),
           /Tree (tiers, garland, bulbs, ornaments, Star, gifts), /Sofa (Sofa, Armchair, FloorLamp), /CoffeeTable (milk, cookies)
  Stations/Shredder, /Workshop, /ElfHouse, /TeamUpgrades, /ExitDoor
  Decor/Train (track + ToyTrain), /Blocks (corner stairs), /Toys (nutcrackers, drum, blocks, TornPaper)
  Outside/Trees (133 pines), Outside/Mountains
  Spawns/Doormat (SpawnLocation), DoormatTrim
  Zones/VoidZone, PresentArea, SpawnArea
  Boundaries/InvisibleWall_North|South|West|East, InvisibleCeiling
  FX/SnowNorth|SnowWest|SnowEast (emitters), RoomFill1–4, SpawnFill1–2 (PointLights)
ServerStorage.ShapeLibrary   38 shapes created from MeshIds + ShapeKit (editor tool)
```

## Hooks for the scripts

| Tag | On | Attributes / notes |
|---|---|---|
| `PresentAnchor` | `Present.PresentAnchor` (centre of the 60³ box) | `Size` = 60, `Layers` = 12, `FloorY` (bottom of the present). PresentService builds the active layer's tiles here and hides `PresentPreview` |
| `SellZone` | `Stations.Shredder.SellZone` (in front of the conveyor) | `Station` = "Shredder" |
| `StandZone` | `Stations.Workshop.ShopZone` | `StandId` = "RunShop", `PromptText`; `PromptAnchor` on the counter |
| `StandZone` | `Stations.TeamUpgrades.TeamZone` (around the coffee table) | `StandId` = "TeamUpgrades" |
| `ReturnZone` | `Stations.ExitDoor.ExitZone` | `Destination` = "Lobby" |
| `ElfSpawn` | `Stations.ElfHouse.ElfSpawn` (in front of the door) | where bought elves walk out |
| `VoidZone` | `Zones.VoidZone` | `Action` = "ReturnToSpawn" |
| `AreaZone` | `Zones.PresentArea / SpawnArea` | `Area` |
| `InvisibleWall` | `Boundaries.*` | the log walls are real; the south railing side needs the invisible wall |

Reach: the toy-block stairs at the four corners go up to 18 studs; the rest of the reach comes from tool range (DESIGN §3).

## Look and budget

- Night outside (ClockTime 20.6, stars, moon), warm interior:
  - fireplace light 60 studs (shadows on), tree glow, star, lamp, candles, Shredder lamp;
  - 6 hidden fill lights.
- ColorCorrection "CozyGrade". Lighting.Technology still to set by hand (Future).
- About 2,200 parts (1,570 MeshParts), 14 lights, 16 GUIs, 3 snow emitters + 1 Fire.

## Still to do

- [ ] [You] Lighting.Technology = Future, then publish this place.
- [ ] [Claude] Scripts: PresentService (tiles per layer), TearService, Bag/Sell, RunShop, elves, train animation, fire flicker.
- [ ] [Claude] Story intro cutscene (TODO-build week 2) uses the fireplace, the elf house and the present.

## PresentTest: the tear mechanic prototype (2026-11-08, TEST ONLY)

What it does, with no economy and no upgrades:
- 12 layers. Each layer is tiles on 5 faces; the bottom sits on the rug and doesn't count. Hold click or hold tap to tear.
- A layer clears only when **every** tile of it is gone. Then the next layer, 4 studs smaller, takes the core's place.
- The box keeps sitting on the floor: side walls are 2 studs thick, the top 4.
- Layer 1 has 442 tiles; the counts go down from there.

| Piece | Where |
|---|---|
| Config (sizes, reach 30, tear cooldown 0.15 s, HP per layer, TeamHP 0.35, look per layer) | `ReplicatedStorage.PresentTest.Config` |
| Remotes `Tear` (client → server, tile) and `Fx` (server → clients) | `ReplicatedStorage.PresentTest` |
| Server: builds the layers, keeps HP, checks reach and rate, clears the layer, finale, reset | `ServerScriptService.PresentTestServer` |
| Client: hold-to-tear raycast, green/red target box, HUD, debris, banners, last-tile highlight, jump-pad arc | `StarterPlayerScripts.PresentTestClient` |
| 4 jump pads on the 18-stud corner blocks: they launch you onto the top of the current layer | `Workspace.LivingRoom.PresentTest` |

How the server works:
- At runtime it moves `PresentPreview` into ServerStorage.
- Tiles live in `Present.PresentTiles`, which has attributes `Layer`, `LayerName`, `Remaining`, `Total` and `TopY`.
- On start it prints a solo estimate to the Output: about 4,300 tears, about 10.8 min of pure tearing at 0.15 s, walking not included.

Play-tested 2026-11-08 by firing the remotes from the client:
- tears count, and a tile out of reach is refused;
- a pad lands the player on top (y 67);
- clearing all 442 tiles of layer 1 built layer 2 (405 tiles, core 52);
- the last-tile highlight turned on;
- no errors.

Not tested: the finale after layer 12, and how it looks (screen capture only gave black frames).

To delete it: remove the 4 pieces above and put `PresentPreview` back.
- **DEV: CLEAR LAYER** button (right edge of the screen) → remote `PresentTest.SkipLayer`: the server clears the whole current
  layer. It only works in Studio or for user id 5150166103 (`DEV_IDS` in the server script). Tested 2026-11-08: 12 presses
  go through all 12 layers (442 → 405 → 353 → 274 → 245 → 205 → 146 → 125 → 97 → 58 → 45 → 29 tiles), then the finale
  plays and the present resets to layer 1.
