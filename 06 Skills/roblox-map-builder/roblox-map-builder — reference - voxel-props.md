---
type: source
tags: [snapshot, roblox-map-builder]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-map-builder/reference/voxel-props.md"
---
> Снимок `rstudio-skills/roblox-map-builder/reference/voxel-props.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-map-builder]] · Репозиторий: [[rstudio-skills]]

# Voxel / stud-block prop style (reference)

Source: TikTok @cordhub_ "Btw, 10 min + Codex" (2026-11-23, studio-brain `05 Sources/TikTok — Batch 2026-11-23.md`,
tt03). Owner: use these as the reference for a second building style — detailed voxel props.

Files in `voxel/`: `chest.jpg`, `gift.jpg`, `safe.jpg`, `potion.jpg`, `crown.jpg`, `moneybag.jpg`, `crystal.jpg`,
`lantern.jpg`, `egg.jpg`, and the whole clip `voxel-props-showcase.mp4` (25 s, turntables).

## What makes the style (read from the frames)
- Everything is built from **small cubes on one grid** (≈ 1 unit), no rotated parts except whole sub-assemblies.
- **Stepped silhouettes** for round shapes (potion bulb, egg, money bag, crown points) — 1-cube steps.
- **Bright saturated flat colours**, 2–3 per prop + one accent (gold trim, gems, red heart tag).
- **Trim / frame bands** in a contrasting colour (chest bands, gift ribbon, safe rivets, lantern frame).
- **Surface detail = slightly raised or inset single cubes** (studs pattern on the gift, rivets, gem squares),
  not separate meshes.
- Small story details: tag on the gift, cork + label on the potion, coins on the floor, glowing core in the
  lantern, gems on the crown.
- Shown on a Roblox studs baseplate with soft sky — props read well at small size.

## Use
- Same props as typical simulator rewards/shop items: chest, gift, safe, potion, crown, money bag, crystal,
  lantern, egg.
- Build with the ShapeKit block primitives on a fixed grid; merge per colour for performance
  (see roblox-starter-kit `reference/performance.md`).
