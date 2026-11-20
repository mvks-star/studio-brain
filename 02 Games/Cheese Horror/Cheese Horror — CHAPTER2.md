---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/CHAPTER2.md"
---
> Снимок `r-projects/Cheese-Horror/CHAPTER2.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# Cheese [Horror] — Chapter 2: THE RAT LAB

Built **2026-11-15** in Studio. Not published yet.

## Story

The Chapter 1 elevator doesn't stop at the bottom. It takes the player down to **Cheddar Labs, Sublevel B2**, an underground lab under the cheese maze.

- The maze was only **phase one** of an experiment.
- The giant rat is **Subject R-7**. It grew on aged cheddar, learned to open doors, and broke out of its tank.
- The player has to collect **8 cheese samples**, find **two keycards**, and ride the **freight lift** to the surface.
- The ending sets up Chapter 3: "You escaped the RAT LAB! Chapter 3 is coming…"

Story beats in the world, in order of play:

| Where | What the player sees |
|---|---|
| Arrival | The elevator car marked "B2" and the **CHEDDAR LABS** sign. Terminal LOG: "Welcome, test subject. The maze above was only phase one." |
| Specimen hall | Five tanks with green liquid and rat shapes inside. Terminal LOG 14: "Subject R-7 grows faster on aged cheddar. It learned to open doors." |
| Broken tank | R-7's tank is smashed, with a green puddle and glass on the floor. Terminal LOG 21 in red: "CONTAINMENT BREACH. R-7 IS LOOSE." |
| Generator hall | The generator and the freight lift. Terminal: "Scanner needs all 8 cheese samples. Then: SURFACE." |

## How you get in

- **From the end of Chapter 1.** After the elevator, the escape screen says "but the elevator keeps going down… CHAPTER 2: THE RAT LAB" and shows a new **CHAPTER 2 ▶** button.
  - If the server hasn't counted the escape, the player respawns as before.
- **From the lobby.** The GAME MODES window has a 5th row, **CHAPTER 2: THE RAT LAB**.
  - It is open to anyone who has escaped Chapter 1 at least once (profile `Wins ≥ 1`, player attribute `Chapter2Unlocked`).
  - Everyone else sees "ESCAPE CHAPTER 1 TO UNLOCK".

## Gameplay

| Thing | Value |
|---|---|
| Map | 220 × 180 studs, ceiling at 18. Lab walls: dark lower band, yellow trim, concrete above. Floor: slate. |
| Zones | **A, Arrival & Security** → red door → **B, Specimen Hall** → blue door → **C, Generator & Freight Lift**. |
| Keycards | Red is in zone A, Blue is in zone B, each on a desk. A server prompt "Take" (hold 0.4 s) sets the player attribute `CardRed` / `CardBlue`. |
| Doors | They open **only for the player who has the card**: on the client the door slides up, its collision turns off, and the reader lights go green. |
| Cheese samples | Need 8. Up to 10 on the map at once, from 14 spawn points across all 3 zones. Respawn after 8 s. |
| Rat | One R-7, speed 18. It can pass the doors: collision group `Ch2Door` doesn't collide with `RatBody`, and the doors have `PathfindingModifier.PassThrough`. |
| Reward | +15 coins per sample, **+600 on escape**, +250 extra if under 5 min. After escaping, the player goes back to the **lobby** (`ExitToLobby`). |
| Light | 20 fluorescent lamps on a grid (every 2 cells, dim, brightness 0.8). Every 4th lamp flickers. Ambient (58,66,64). |
| Entry | A short camera fly to the CHEDDAR LABS sign. The objective comes as one notification from ModeClient. |

## Files and tags

- **Map:** `ServerStorage.ModeMaps.Chapter2`
  - folders: Walls, Doors, Keycards, Decor, Story, Lights, CheeseSpawns, Exit;
  - parts: Floor, Ceiling, Zone, Start, RatSpawn.
  - The attribute `OpenEdges` stores the maze, so the walls can be rebuilt the same way.
- **Config:** `ModesConfig.Modes.Chapter2`, with `Story`, `AlwaysOpen`, `RequiresChapter1`, `ExitToLobby`, `Keycards`. `ModesConfig.AlwaysLoaded()` lists the arenas that are always loaded.
- **Server:** `ModeService` keeps Chapter 2 loaded, gates entry, handles the keycard prompts, and exits to the lobby.
- **Client:**
  - `Functionality/Chapter2Client` handles the doors, cards, flickering lamps, spinning cards and the intro;
  - `ModesWindowClient` has the 5th row;
  - `ElevatorHandler` adds the CHAPTER 2 ▶ button.
- **Tags:** `Ch2Door` and `Ch2Keycard` (attribute `KeyColor` = Red/Blue), `Ch2Flicker`, `ModeCheeseSpawn`, `ModeExit`.
- **Analytics:**
  - the funnel `Mode_Chapter2` (Play → Cheese 1 → Half → All → Escaped);
  - events `Mode_Chapter2_Play/_Escape/_Death/_Revive`, `Chapter2_CardRed/CardBlue`.

## Play test (2026-11-15)

- The arena loads with 10 samples and 1 rat.
- Pathfinding with the rat's agent (radius 3.5):
  - 14 of 14 sample spots are reachable (one spot was inside the generator and was moved);
  - start → exit through both doors works.
- The first build had the doors walled over. I found it with this pathfinding check and rebuilt the walls with 16-stud doorways.
- The Red keycard prompt shows. After taking it: `CardRed` is set, the door doesn't collide, the reader is green, the card is hidden, the player walks through, and the Blue door stays shut.
- Exit with 8 samples: 600 coins, back to the lobby, `Chapter2Escapes = 1`.
  - The first try failed: `leave` was called before it was declared. Fixed with a forward declaration.
- The GAME MODES window shows 5 rows; Chapter 2 is open for a player who has escaped Chapter 1.
- No console errors.
- **Not checked live:** the CHAPTER 2 ▶ button after a real Chapter 1 escape (that needs the whole chapter played), and several players in Chapter 2 at once.

## Ideas for later

- Chapter 3, "The Surface": the freight lift opens into the factory above.
- A short animation of R-7 breaking out of its tank, played once on the first entry.
- A badge for escaping Chapter 2.
