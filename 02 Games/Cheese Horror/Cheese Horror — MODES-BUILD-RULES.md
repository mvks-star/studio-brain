---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/MODES-BUILD-RULES.md"
---
> Снимок `r-projects/Cheese-Horror/MODES-BUILD-RULES.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# Cheese [Horror]: how game modes are built (owner's rules)

Written **2026-11-10** from the owner's notes. Follow these for every mode and map. Don't ask the owner again.

## Game structure

- **Chapter 1** (the main maze) is always open and is never changed by modes.
- **Modes are separate arenas** next to the map. In the lobby, the **GamemodesZone** circle opens the **GAME MODES** window: **1 permanent mode + 3 rotating modes**, one active at a time, switching every 12 h.
  - Permanent: Shifting Maze.
  - Rotating: Rat Rush → Lights Out → Coin Frenzy.
- Each mode has **its own map**: `ServerStorage.ModeMaps.<Id>`. ModeService copies only the permanent map and the current rotating map into `Workspace.ModeArenas`.
- Required parts in a map folder:
  - `Start`: where the player appears;
  - `RatSpawn`: where the rat appears;
  - `Exit`: the exit model with an `ExitPad` tagged `ModeExit`;
  - `CheeseSpawns`: points tagged `ModeCheeseSpawn`;
  - `Zone`: the arena bounds.
- Config: `ReplicatedStorage.Configs.ModesConfig`.
- The cheese counter is the **left HUD counter**. It switches between Chapter 1 (x/10) and the mode (x/N) by itself; don't add another counter. Each pickup flies a 3D cheese into the counter.
- Rat traps (the AI rat drops them while chasing) are on in **every mode except Rat Rush**.

## Map style

- Walls and floor: **SmoothPlastic**, not wood, with the cheese texture `rbxassetid://4627623041` on every face.
- **Every mode must look different.** The same yellow cheese walls with no decoration is bad. Give each map a theme: tint the walls and texture, use its own light colour, and add themed props. Think like a level designer: will it impress the player, without hurting the eyes?
- Shifting Maze: **more orange and darker** than the others.
- Crumbs (`Crumb` parts) must be barely visible; the square looks low quality.
- Toolbox models: **check every descendant right after inserting**. Delete every Script, LocalScript and ModuleScript at once.

## Light

- Lamps go on an **even grid** over the whole map, whether there is a wall there or not.
- Lamps are **far apart** and **not bright**. Never scatter them randomly or pack them close together.

## Exit

- Copy the **Rat Rush exit** (the owner's model) for every map:
  - a wood frame;
  - a **black wall** inside the arch, not an empty hole;
  - an **invisible** `ExitPad`.
- **No neon pads** anywhere (no neon floor pads at the exit or the start). The `Entry` pads are removed. Players return through the "← LOBBY" button.

## Boost pads (all modes, the most in Rat Rush)

- **One part only**, never part-in-part, and no cylinder:
  - an invisible block `BoostPad` (tag `BoostPad`, CanCollide off, CanTouch on);
  - local -Z = the direction of travel.
- On it, a flat **Beam** with chevron texture `rbxassetid://6798365555`:
  - attachments `Front` = A0 and `Back` = A1, both with Orientation (0,0,90) so the beam lies flat;
  - `TextureSpeed` is **negative** so the arrows move forward (a positive value scrolls toward A1). Checked 2026-11-11.
- Builder: `ServerStorage.ShapeLibrary.BoostPadKit.make(folder, floorPos, dir, opts)`. It picks the corridor direction with raycasts.
- Stepping on a pad gives a **white dash effect** on the player for as long as the boost lasts.
- Counts (2026-11-11): Shifting Maze 16, Rat Rush 14, Lights Out 8 (pale blue, glows in the dark), Coin Frenzy 8.

## UI rules for modes

- **No ModeHUD / "← LOBBY" button.** You leave an arena only through the EXIT or by dying.
- **Don't create new ScreenGuis with off-theme frames.** Use the existing GUI and its style.
- The GAME MODES window has **no close button** (it closes when you step off the circle) and no info line. Rows fill the full width.
- The zone sign (`GamemodesZone.SignAnchor.ModesSign`):
  - purple text gradient;
  - the timer goes on its own line: `NEXT MODE IN\n00:00:00`.
- Levitating crystals stay below the sign.

## Decor workflow (owner, 2026-11-11)

- Build decor with the **roblox-map-builder skill** (rstudio-skills repo, ShapeKit plus catalogued shapes), not toolbox crates or barrels.
  - Each prop is a small composition of shapes and parts, in the theme palette.
  - Never place one prop copied in one colour.
- **Don't put decor into maps until the owner approves it.**
  - Build **one sample of each prop beside the map** (`Workspace.ModeDecorSamples/<Map>`, on a plinth with a name plate).
  - The owner says which to keep or redo; only then place them with the same builders (`ServerStorage.ShapeLibrary.DecorProps`).
- Samples so far:
  - Shifting Maze: CheeseWheelStack, MouseHole, BrassLantern, WallWarningSign;
  - Rat Rush: SewerPipe, RatNest, ToxicBarrel, DrainGrate;
  - Lights Out: Candelabra, MoldCrystals, WineBarrelRack, CobwebCorner;
  - Coin Frenzy: CoinPile, TreasureChest, CrownPillar, GoldBars, DiamondPedestal.
- Old decor was moved to `ServerStorage.MapBackups`; nothing was deleted.
- Shapes SQ186, SQ187 and SQ188 render with missing faces in this place. Don't use them; use Part cylinders.

## What each map looks like now (2026-11-10, second pass)

| Mode | Theme | Walls / texture tint / floor | Lamp colour | Props | Arena ambient (client) |
|---|---|---|---|---|---|
| Shifting Maze | Aged cheddar, dark orange | (150,76,24) / (225,140,75) / (120,62,22) | warm orange | the original Deco and crumbs, boost pads | (95,58,38) |
| Rat Rush | Rat sewer nest, moldy olive cheese | (140,132,70) / (205,210,140) / (92,86,52) | sickly green-yellow | rusty pipes, barrels, crates | (72,78,52) |
| Lights Out | Blue cheese cellar | (92,108,140) / (170,190,235) / (58,66,88) | cold blue | candles (they give their own light in the dark), crates, barrels | full darkness, glowing cheese |
| Coin Frenzy | Golden vault | (232,178,40) / (255,225,130) / (190,140,35) | warm gold | piles of treasure, coins and gold bars, barrels | (110,92,58) |

- **Lamps:** an even grid about every 48 studs at height 17. PointLight range 32, brightness 0.35–0.4, no shadows.
- **Exit:** the owner's Rat Rush exit (wood arch, dark `FogPart` wall, invisible `ExitPad`) is copied into every map, set against the outer wall in the far corner.
- **Props:** every toolbox prop has had its scripts deleted (pipe: 2, candle: 6). They are in `ServerStorage.ModeDecor` and are placed in cell corners with `CanCollide = false`, so they never block a corridor or the rat.
- **Boost pads:** the pad part is invisible.
  - A flat `Arrows` part carries a chevron Texture (tag `BoostArrows`); the client scrolls it like a treadmill.
  - A boost gives a white Trail plus white speed streaks on the character, and a small FOV kick for the local player, for as long as the boost lasts.

## Whole game: feel and feedback (owner's notes, 2026-11-11)

- **Every important world event gets a short cutscene** through `ReplicatedStorage.Modules.Cutscene`:
  - the camera flies to the event, shows it, then flies back;
  - player controls are off meanwhile.
  - Done so far: glass capsules, the correct lever (bucket drains), the plank, the final vault door. Use the same module for new puzzles.
- Impacts get VFX plus a **small** camera shake (`Cutscene.Shake`). Example: the plank drop uses brown dust and wood chips (`PlankDust` preset).
- Sounds go through `SoundController.PlayLocal(<name in SoundService.SFX/Tools>)`.
- Things don't fly out of the player's hands. They **drop / snap into place** in the world.
- Saved progress (`savedProgress` in the handler, like LeverHandler) restores the end state instantly, with no cutscene.
- Levitating decor: tag `Levitate`, plus attribute `Wander` (radius) so it moves around instead of bobbing in place. Keep it below signs.

## Before every publish (since 2026-11-15)

- Run `require(game.ServerStorage.QA.PrepublishCheck:Clone()).Run()` in Edit, then `.RunPlay()` on the Server during Play. Everything must be OK.
- Never put an invisible volume (particles, zones) between the player and anything they click or use through a prompt. On Nov 11 that broke the final puzzle for 2.5 days.
- Doorways and corridors the rat must pass need to be **≥ 14 studs** wide (agent radius 3.5 plus 4-stud navmesh voxels). Check reachability with PathfindingService, using the rat's agent, from RatSpawn to every cheese spawn.

## Balance

- Cheese needed per mode: slightly more than the first version, because there are many spawns (raised 2026-11-10).
- Coin Frenzy had too much cheese at once. On 2026-11-11 it went from 30 on the map / respawn 5 s to **20 / 7 s**. Needed stays 12.
- Collected cheese resets on death.
