---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/MAP-STYLE.md"
---
> Снимок `r-projects/Cheese-Horror/MAP-STYLE.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# Cheese [Horror]: how the maze is built, and rules for new building

Measured on **2026-11-08** in Studio: wall sizes, raycast samples of corridor widths on a 6-stud grid, every light, `Lighting`, the rat and player sizes.
The order of keys, doors and items is in [[Cheese Horror — MAP-LOGIC|MAP-LOGIC.md]].

## 1. What the maze is now

### Walls and style
- **147 wall parts** directly in `Workspace.Maze`. Almost all are **Wood, BrickColor "Dark orange"**, with the cheese-hole texture `rbxassetid://4627623041` on every face (706 Textures).
- **Wall height ~21 studs** (87 of 147). Thickness is **~4 studs**.
- **No ceiling.** The maze is open to a night sky, and the walls are what hide the routes.
- The whole maze is about 700 × 450 studs. The main walkable zone (everything reachable without a key door) is about **2,950 cells of 4×4 studs**.

### Corridors
Raycast widths at 2,705 points inside the maze:

| Width (studs) | Share | What it is |
|---|---|---|
| < 8 | 3% | Corners and wall ends |
| 8–16 | 10% | The few real corridors |
| 16–40 | 44% | **Most corridors** (median ~28) |
| 40+ | 43% | Rooms and big halls |

**Sizes that matter:**

| | Size (studs) | Walk speed |
|---|---|---|
| Player | ~5 × 6 × 4.5 | 20 |
| AI rat | **11.5 wide × 14 tall × 21.5 long** | 18 |

What this means: corridors are 3–6 player widths and 2+ rat widths. The player is only 10% faster than the rat. There are **no chokepoints and nothing that only a player can fit through**, so the only way to lose the rat is to outrun it or reach the safe zone.

### Themed rooms

| Folder | Theme | Inside | Size (studs) |
|---|---|---|---|
| Room1 (Red) | Press / warehouse | 3 levers (`Press`), pallets, boxes | 48 × 48 |
| Room2 | Big storage | 8 shelves, 18 boxes, a cheese | 298 × 136 (the largest) |
| Room3 | Factory | 4 conveyors, a portal, 6 stands, shelves | 64 × 150 |
| Room4 | Storeroom | Shelves, pallets, 4 barrels | 77 × 50 |
| Room5 | Flooded pump room | Water, 4 valves, waterfall, fake floor | 34 × 103 |
| Room6 | Lever puzzle room | 2 `LeverSystem`s, boxes | 62 × 44 |
| Room7 | Dining room / kitchen | 4 tables, 8 seats, plates, ice cube, carpet floor | 98 × 99 |
| FinalRoom | Vault | Collector hole, vault, signs | 35 × 21 |
| PuzzleSystem | Wire panel | 16 rotating pieces | 24 × 27 |
| Elevator | The exit | — | — |

Each room has **one prop theme**, and its key and door share **one colour**.

### Doors
- **8 key doors**: Grey, Red, Yellow, White, Brown, Blue, Green, Purple.
- Each door is a **DiamondPlate slab 9.3 × 10.3** with a **Metal lock 4.1 × 5.5**. The only difference between doors is the colour of the slab and the key.
- Doors open once and stay open. Neither players nor the rat can close them.

### Light
- `ClockTime = 0` (night), but **`Ambient = 0.54` grey**, so the maze is evenly lit.
- In the live game, `Init` sets **FogEnd = 100** (black fog); in Studio it is 1000.
- **No Atmosphere, ColorCorrection or Bloom.**
- **119 identical white PointLights** (`Workspace.Light`): range 18, brightness 1, about one every 24 studs, at height 11.
- There are only 4 coloured accents (SurfaceLights in Room3 and the LeverSystem).

The result: flat, even light with no dark zones and no colour per area. It reads "night" but not "horror".

### What players can use to escape the rat
- The safe zone at the lobby (`Maze.SafeZone`).
- A revive (with the shield).
- One teleport pad.

**No hiding spots, no player-only gaps, no doors to close behind you.**

## 2. Rules for new building (rooms, chapters, modes)

1. **Corridor sizes.**
   - Main corridors: **14–18 studs**. The rat (11.5) still fits but barely turns.
   - Rooms: **30–60 studs**.
   - Alternate them: narrow → room → narrow. A 28-stud corridor is a hall, not a corridor.
2. **"Mouse holes", the player-only escape.**
   - An opening **6 wide × 7 tall** at floor level: the player fits, the rat (11.5 × 14) does not.
   - Put one every **40–60 studs** of corridor, plus one in every room.
   - Mark them with cheese crumbs or a small warm light, so players learn: run to the yellow light.
3. **No dead ends longer than ~30 studs.** Every room needs **2 exits**. A dead end with the rat behind you is an instant death, and that feels unfair, not scary.
4. **Light as navigation.**
   - Drop `Ambient` to ~0.2–0.3 and add a light Atmosphere (Density ~0.35, brownish haze).
   - Lights go in **pools**: 2–3 lamps, then a 15–20 stud gap of darkness.
   - Each themed room gets **its door's colour** (red light in the Red room, blue in the Blue room…). The player knows where they are without a map.
   - The lamp nearest to the rat flickers. That is a warning, not just a mood.
5. **Doors.**
   - A coloured glowing strip on the frame. The lock shows the key icon from a distance.
   - Opened doors should **stay visibly open**: the slab sinks and a green light turns on.
6. **One theme per room, read from far away.** One big hero prop (a press, a waterfall, a long dining table) plus 2–3 small repeated props. That is already how Room1/5/7 work, and they are the most memorable.
7. **Height.** The walls (21) hide everything, and there is no ceiling. New rooms can use **ceilings with holes** (pipes, vents) for darker spaces. Open corridors stay open-topped so the night sky stays.

## 3. Dynamics (because running down long corridors is boring)

| Idea | What happens | Cost |
|---|---|---|
| **Shifting Maze** (tried in the test zone, section 4) | Walls sink into the floor for 18 s and open shortcuts. They glow red 3 s before moving. | Done |
| Slam shutters | The player pulls a lever, a shutter drops behind them, and the rat breaks it in 4 s | Low |
| Mouse holes (tried in the test zone) | Player-only gaps (rule 2) | Building work |
| Blackout | Every 2–3 min the lamps die for 10 s, and only the flashlight and glowing cheese are visible | Low |
| Rat vents | The rat can jump into a vent and come out somewhere else (sound cue first) | Medium |
| Cheese rain | Coins and cheese fall into one random room for 20 s, so players rush there | Low |
| Collapsing floor | A corridor section falls into the water (Room5 style) after the first player runs over it | Medium |

## 4. Test zone and the "Shifting Maze" test mode (Studio only, not in the plan)

The owner asked to try the ideas **beside the map**, without touching the real maze and without adding unapproved modes to the plan. The main maze is untouched; everything is in a separate test zone.

### Building rules from the owner (Nov 8)
- Supports and structures → Material **Wood**.
- Anything that should blend in → the **cheese texture on all 6 faces**.
- The zone floor now has the cheese texture (the owner changed it).
- Parts that only hold a light → **CanTouch = false, CanQuery = false, Transparency = 1**.
- No colour lights unless they mean something (the red/blue room light was removed).
- No standalone props in the middle of a room: the cheese wedges let players circle the rat too easily, so they were removed.

### Where and how
- **Where:** `Workspace.TestMaze`, at X≈450 (empty space east of the map), 160 × 160 studs.
- **Getting there:** press Play in Studio and step on the purple **TEST ZONE (Studio)** pad 14 studs from the spawn. The purple **Entry** pad at the zone entrance brings you back.
- **Live game:** `TestZoneService` deletes the whole folder when the server starts outside Studio, and the mode only runs in Studio (`StudioTestMode`; the live `Rotation` is Classic only). A publish changes nothing for players.

### The zone (rebuilt bigger on Nov 8, night)
- A **12 × 12 grid** of 20-stud cells, so the zone is **240 × 240 studs** (it was 160). Corridors are 16 studs. Same wood/cheese walls, with loops.
- **4 rooms of 40 × 40** with warm light. **10 mouse holes** (6 × 7: the player fits, the rat does not).
- Light pools: 53 invisible warm lamps with dark gaps. The client darkens the zone while you are inside.
- The owner's cheese floor was kept and only resized. Under the Entry pad there is a small apron with the same texture, so the return pad can be reached.
- Spawn points for the mode's cheese: one invisible point in every corridor cell (tag `ModeCheeseSpawn`, 127 points).
- The **EXIT** is a Wood arch over a pad (tag `ModeExit`) in the far corner, diagonally across from the entrance.

### The mode (`ModesConfig.Modes.ShiftingMaze`, `ModeService`, `ModeClient`)

**Goal and reward:**
1. Pick up **8 pieces of cheese**. There are 18 on the map at once, and each picked piece respawns somewhere else after 8 s. Each piece gives **+5 Cheese Coins**.
2. With 8 pieces the **EXIT opens for you**: the top of the screen says "EXIT IS OPEN! RUN!", and the arch glows green through the walls.
3. Step under the arch: **+150 coins, plus 100 if you got out in under 2 minutes**. You are teleported back to the start and can run again.
4. If the rat kills you, **the cheese you collected is gone**.

The HUD at the top shows "🧀 3 / 8 CHEESE". Player attributes: `ModeCheese`, `ModeEscapes`, `ModeBestTime`, `ModeLastReward`. Coins are logged in economy as `ModeCheese` / `ModeEscape`, and each escape as the custom event `Mode_ShiftingMaze_Escape` (seconds).

| Mechanic | How it works | Tuning |
|---|---|---|
| **Sinking walls** | 18 walls (`ShiftKind = "Sink"`). Every **7 s**, 4 of them glow red for 1.5 s, sink, stay open **6 s**, then rise | `Interval`, `WallsPerShift`, `OpenSeconds` |
| **Pop-up walls** (new) | 14 walls hidden under the floor in open passages (`ShiftKind = "Rise"`). Every 7 s, 3 of them show a **red strip on the floor** for 1.5 s, then pop up and **block the passage for 6 s**, then drop again. Anyone in the gap is pushed out first | `RisesPerShift`, `RiseSeconds`, `WarnSeconds`, `MoveSeconds` |
| **Boost pads** | 16 Wood pads, speed **20 → 32 for 3 s**, the same pad works again for you after 6 s, VFX | `Boost.*` |
| **Rat traps** | **Up to 12** on the map, **every 5 s** while chasing, at least 14 studs apart. **Frozen 3 s**. A trap nobody stepped on disappears after **60 s** | `Traps.*` |
| **Disarm** | Hold E for 1.2 s next to a trap: it disappears, and you get a speed boost | `Traps.DisarmSeconds` |
| **Banned tools** | Speed/Fusion coil, rainbow carpet, witch broom go back to the backpack | `BannedTools` |

### Verified in a play test (Nov 8, night)
- **Walls at start:** 18 sinking walls and 14 hidden pop-up walls. During play both kinds move at the same time (seen: 4 open, 3 up).
- **Cheese:**
  - 18 pieces on the map.
  - 8 pickups gave count 8/8 and +40 coins.
  - The exit gave +250 (150 + fast bonus) and reset the count to 0.
  - The player was teleported back to the start, and the cheese respawned to 18.
- **HUD:** "🧀 0 / 8 CHEESE". The exit sign reads "EXIT (0/8)".
- **Traps:** 9 on the map at once after 75 s of chase. The cap is 12; the count kept growing because each trap lives 60 s.
- No console errors.

### Not checked yet
- Disarm through the real E prompt.
- How the VFX and the red floor strips look on screen.
- Whether the rat gets stuck at a mouse hole.
- Balance. 250 coins for a 2-minute run may be a lot next to the 400-coin ticket exchange; it is easy to change in `Collect`.
