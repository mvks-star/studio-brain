---
type: source
tags: [snapshot, roblox-map-builder]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-map-builder/reference/workflow.md"
---
> Снимок `rstudio-skills/roblox-map-builder/reference/workflow.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-map-builder]] · Репозиторий: [[rstudio-skills]]

# From a reference picture to a finished map

Worked example: the Unwrap THE Present lobby rebuilt from a plan screenshot on 2026-11-05.
The plan showed a fenced square, 4 portals north, a column of 4 shops west, a Christmas tree
east, 5 spawn pads and 3 leaderboards south, pines and rocky mountains outside.

## 1. Read the picture into a plan (write it down before building)

- Pick axes: **north = -Z**, east = +X. Measure the terrain surface: `K.groundY(0, 0)`.
- Size the play area from the number of things in it and walking distance. A lobby should cross in
  6–10 s at 16 studs/s: 100–160 studs. Unwrap: 140 × 104 (fence at x ±70, z ±52).
- For every element: position, what it faces, footprint. Leave 10+ studs of open floor in front of
  anything interactive (pads, counters), and keep the spawn → main action (portals) line clear.
- Translate the labels in the picture into ids you'll script against: Portal 1–4 → Solo / Friends /
  Public / Hard; shops → Shop / Upgrade / Classes / DailyReward; boards → TopPlayers / MostPresents / TopClans.

Unwrap plan (in studs):

| Element | Position | Faces |
|---|---|---|
| 4 portals | x = -27, -9, 9, 27; z = -41 | south (spawn) |
| 4 stalls | x = -57; z = -30, -12, 6, 24 | towards (0, z·0.45) |
| Christmas tree | (52, -2) | — |
| 5 spawn pads | x = -24..24 step 12; z = 30 | north |
| 3 leaderboards | x = -36, 0, 36; z = 46 | north |
| Fence + invisible walls | rectangle ±70 / ±52 (walls 2 studs outside) | — |
| Forest | 4 bands, 7–34 studs outside the fence | — |
| Mountains | ring r 150–195 (x stretched ×1.15) | — |

## 2. Back up and lay out folders

```
ServerStorage.MapBackups/<OldName>_<date>     the previous map, untouched
Workspace.Lobby   (attrs: PlaceRole, Layout, GroundY, HalfX, HalfZ)
  Map/Ground, Map/Fence, Map/Trees, Map/Mountains, Map/<Feature>, Map/Decor
  Portals/  Stands/  Leaderboards/  Spawns/  Zones/  Boundaries/  FX/
```

Store layout numbers as attributes on the root folder: later calls read them instead of hard-coding.

## 3. Blockout → hooks → dress

1. **Structures first, at final positions** (portals, stalls, boards, spawns). One `execute_luau` per
   element type, each ends with `return K.budget(folder)`.
2. **Hooks while you build them**: every interactive thing gets its `Zone` (tag + attributes),
   `PromptAnchor`, `LeavePoint`, status billboard, `PrimaryPart = zone`.
3. **Boundaries**: fence (visual), `K.wallBox` / `K.wallRing` (+ ceiling), `VoidZone` 45 studs under the ground,
   `AreaZone`s for music/analytics (Spawn, Portals, Lobby).
4. **Dressing last**: forest, mountains, presents, lights, snowfall. These are the part-heavy layers;
   `task.wait()` every ~50 models.

## 4. Verify

- **Overview**: three-quarter shot over the south edge (`camera (0, 115, 120) → (0, 0, -2)`). Compare with the
  picture: same zones in the same places?
- **Player view**: from the spawn at eye height (`(0, 9, 40) → (0, 9, -20)`). Is the main action visible
  and readable? Are signs facing you?
- **Close-ups** of every sign/board (text renders a moment late: re-shoot before calling it missing).
- **Geometry checks without screenshots**: ASCII silhouette of a model (gotchas.md) when captures time out
  or to confirm a mesh's orientation.
- Fix → re-shoot. Typical fixes from the Unwrap build: pastel neon (use deeper colours), flat-looking
  roofs (steeper ramps + snow following the slope), overlapping neighbours (move one by 6 studs).

## 5. Hand-off

Write a short MAP/LOBBY doc in the project notes: layout table, hierarchy, every tag and its attributes,
what is visual-only, what the user must still do in Studio (Lighting.Technology, Publish), budget numbers.
