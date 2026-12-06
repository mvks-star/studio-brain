---
type: source
tags: [snapshot, roblox-starter-kit]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-starter-kit/reference/performance.md"
---
> Снимок `rstudio-skills/roblox-starter-kit/reference/performance.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[Starter Kit]] · Репозиторий: [[rstudio-skills]]

# Performance and exploit pass (before release)

Status: **untested** — taken from short videos and owner notes; verify each rule in a real game before relying on it.

Sources: TikTok @momentumcash "Your 3D Models Are Killing Your FPS" and @oddblockstudios "Lag Hunt",
owner notes 2026-11-23 (studio-brain `05 Sources/TikTok — Batch 2026-11-23.md`).

## Models and parts (do first, cheapest win)
- **Unreachable / decor parts** (outside the play area, behind invisible walls, too high, pure scenery):
  `Anchored = true`, `CanCollide = false`, `CanTouch = false`, `CanQuery = false`. The engine then skips
  physics, touch and raycasts for them. Owner note: this is the most useful part — physics on objects the
  player can never reach is pure waste.
- **Simplify collisions:** `CollisionFidelity = Box` (or `Hull`) on MeshParts the player only bumps into;
  `Default`/`PreciseConvexDecomposition` only where the exact shape matters (floors you walk on, ramps).
- **Shadows:** `CastShadow = false` on small props, tiny details, things on the ground, interiors.
- **Distant detail:** `RenderFidelity = Automatic` on MeshParts; `StreamingEnabled` with a sane
  `StreamingTargetRadius`; big far scenery as few large meshes, not many small parts.
- **Merge parts that never move separately** (one mesh or one Union per material); keep moving parts
  separate (see blender-image-to-3d game-ready delivery).
- **Measure before and after** (Studio MicroProfiler / `Stats`: part count, draw calls, physics, FPS on a
  phone in Device Emulator) and write the numbers down — no "feels faster".

## Lag Hunt (audit, read-only first)
Four zones, worst problem first:
| Zone | Look for |
|---|---|
| scripts | loops that never rest (`while true` without a real wait, `Heartbeat` doing work every frame for idle things), connections never disconnected |
| parts | too many, too detailed, unanchored decor, precise collisions everywhere |
| effects | particles on phones (`Rate`, `Lifetime`, count of emitters alive), lights with shadows |
| sounds + UI | many playing sounds, huge images, UI updated every frame instead of on change |

**Agent budget (owner rule):** this is routine optimisation — use **one** agent on a cheap model (Haiku/Sonnet)
that walks the four zones in order and reports the top 3 per zone with numbers. Do not spawn four parallel
agents unless the game is big and one pass is not enough. Fix only after the owner picks from the report.

## Exploit protection (server side)
- Every RemoteEvent/RemoteFunction: `typeof` check every argument, clamp numbers, reject unknown ids.
- Rate-limit remotes per player (Starter Kit `RemoteBank` + a per-player timestamp).
- The server decides rewards, prices, positions and cooldowns; the client only asks.
- Distance checks for interactions (prompt/zone the server can verify).
- ProfileStore stays in ServerStorage/ServerScriptService only (see SKILL.md "Частые ошибки").
❓ The owner remembers exploit protection in one of the videos; the captions read at 1 fps did not show it —
re-check after a Whisper transcript.
