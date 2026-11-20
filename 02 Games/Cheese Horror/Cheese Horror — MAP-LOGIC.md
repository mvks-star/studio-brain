---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/MAP-LOGIC.md"
---
> Снимок `r-projects/Cheese-Horror/MAP-LOGIC.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# Cheese [Horror]: map and progression chain

> Written **2026-11-03** from the Studio build (instances in `Workspace.ItemGivers`, `Workspace.Doors`, `Workspace.Maze`) and the owner's annotated map.
> Coordinates are studs (X, Z). On the owner's top-down screenshot **+X points left**, **+Z points up** (lobby at the bottom, exit at the top).

## Rooms (owner's labels)

| Label on map | Meaning | Where |
|---|---|---|
| ЛОББИ | Lobby: every player spawns here | bottom, z ≈ −120 |
| СЕЙВ ЗОНА | Safe zone next to the lobby: **Grey key** | (1, −88) |
| КРАС | Red room = `Maze.Room1`, with 3 levers (`Press`) | left-bottom, center (48, −52) |
| Ж | Yellow | left-top, near (77, 199) |
| КОРИЧ | Brown room | right-top |
| Б | White | right-middle |
| С | Blue | left-middle |
| З | Green | center |
| КОНЕЦ | End: `Maze.FinalRoom`, the cheese collector + vault, the elevator | top, (−3, 206) / elevator (2, 259) |

## The chain (order of the `Chapter1` funnel)

| # | Step | How the player does it | Instances |
|---|---|---|---|
| 1 | Spawned | Joins in the lobby | `PlayerController` |
| 2 | Tutorial done | Grab Grey key → collect a cheese → open the Grey door (tutorial funnel) | `TutorialService` |
| 3–5 | Cheese 1 / 5 / 10 | 10 cheeses spread around the maze and rooms; carried cheese is pulled into the collector at the end | tag `Cheese` ×10 |
| 6 | **Grey key** used | Grey key from the safe zone opens the **Grey door** → the Red room (Room1) | `GreyKeyGiver` (1, −88), `GreyDoor` (20, −63) |
| 7 | **Red key** used | In Room1 there are **3 levers** (`Press`). Each needs a **5-second hold** and lifts its plate for 12 s. **Lever at (59, −60)** → Red key · **lever at (26, −41)** → a cheese · **lever at (59, −38)** → nothing. The Red key opens the **Red door** | `Maze.Room1.Press` ×3, `RedKeyGiver` (58, −67), `RedDoor` (82, 118) |
| 8 | **Crowbar** used | Crowbar is behind the Red door (Room2). Pry the 4 planks blocking the plank stash | `CrowbarGiver` (87, 155), `PlanksBreak` (48, −10) |
| 9 | Yellow key used | Yellow key near Room2 → **Yellow door** | `YellowKeyGiver` (77, 199), `YellowDoor` (−152, 14) |
| 10 | Plank used | Plank from behind the pried planks → lay it on the gap (`PlankSystem`) | `PlankGiver` (61, −14), `PlankSystem` (−152, 57) |
| 11 | White key used | White key across the plank bridge (Room3) → **White door** | `WhiteKeyGiver` (−152, 78), `WhiteDoor` (−126, 143) |
| 12 | Brown key used | Brown key in Room4 → **Brown door** | `BrownKeyGiver` (−175, 158), `BrownDoor` (83, 13) |
| 13 | Hammer used | Room5 is flooded: turn the 4 valves (`ValveSystem`) to drain it → Hammer at the bottom | `Maze.Room5`, `HammerGiver` (104, −5, 70) |
| 14 | Blue key used | Blue key (Room5 area) → **Blue door** | `BlueKeyGiver` (97, −3), `BlueDoor` (−81, 54) |
| 15 | Green key used | Room6 has 2 lever puzzles (`LeverSystem`, 5 levers + bucket each) → Green key → **Green door** | `Maze.Room6`, `GreenKeyGiver` (−105, 43), `GreenDoor` (2, 104) |
| 16 | **Wires** | Wire puzzle: rotate 16 pieces until the wire lights up → powers the elevator | `Maze.PuzzleSystem` (ClickDetectors), `Maze.Elevator` |
| 17 | Escaped | Bring all 10 cheeses into the collector zone (they fly into the hole one by one) → vault opens → escape | `Maze.FinalRoom` (`CheeseCollector`) |

Steps 1–8, 16 and 17 come from the code. For steps 9–15, I placed which room holds which item from instance positions plus the funnel order. Check them on a playthrough.

Extra: a **Purple key / door** (`PurpleKeyGiver` (67, −114), `PurpleDoor` (71, −105)) sits next to the lobby. It isn't part of the funnel.

## Known problems (2026-11-03)

- **Funnel steps 8 (Crowbar) and 16 (Wires) were never logged.** The crowbar isn't consumed, and nothing logged the wire puzzle. That's why both showed up unnamed in Creator Hub. The "66% churn at step 16" was really **Green key → Escaped**. Fixed on 2026-11-03; see the changelog in README.md.
- **The Red key wall (55% quit)** comes from 3 identical levers, a 5-second hold each, and only 1 of 3 giving the key. The fix is the Hint button, which highlights the correct lever.
- **The wire puzzle uses ClickDetectors**, which are unreliable on gamepad and console. Check it on a controller.

## Cheese collector (client, `CheeseHandler`), checked 2026-11-03

Works. Every cheese picked up increases `carried`. Standing in `FinalRoom.Hitbox` flies one cheese every 0.3 s into the `Hole`, updates the `CountLabel` (e.g. 2/10), and opens the `Vault` at 10/10. Tested in play: +2 cheese → the collector showed 2/10.
