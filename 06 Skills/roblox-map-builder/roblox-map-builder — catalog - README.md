---
type: source
tags: [snapshot, roblox-map-builder]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-map-builder/catalog/README.md"
---
> Снимок `rstudio-skills/roblox-map-builder/catalog/README.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-map-builder]] · Репозиторий: [[rstudio-skills]]

# Shape catalogue

561 meshes from two free packs, catalogued 2026-11-05:

| Prefix | Pack | Count | Notes |
|---|---|---|---|
| `SQ001–SQ454` | **ProgramSquid Mesh Pack V2** (`Meshes` folder, every part named "MeshPart") | 454 | Each shape in **Flat** (faceted) and **Smooth** shading. SQ289 is the same mesh as SQ083 |
| `EK001–EK107` | **Effects Kit** (`Meshes` folder; 67 named, 40 "MeshPart") | 107 | Basic shapes, cones, rings, rocks, plants, trees, crystal, crown. The kit also holds ~150 particle demo parts (snowflake, fog, fireworks, rain, sparks): copy their emitters |

Keys follow the packs' display boards: board (Flat, Smooth, Misc), then nearest board label, then
row/column. Names were set by eye on contact sheets **and** cross-checked with the raycast probe.
Where they disagreed, the probe won for slope/taper/holes. Names are guides, not gospel: check
orientation once before mass placement.

## Columns (`shapes.tsv`)

| Column | Meaning |
|---|---|
| `key` | `SQ###` / `EK###`: stable id used by ShapeKit (`K.mesh("SQ348", …)`) |
| `name`, `family`, `shading` | Human name, one of 12 families, Flat/Smooth/Mixed |
| `meshId` | Permanent identity: install-library matches packs by this |
| `meshSize` | Native size of the mesh (X,Y,Z) = its proportions |
| `displayRot` | Rotation the pack used on its display board (most SQ: yaw 180) |
| `hole` | Axis a centre ray passes straight through (Y = vertical hole: rings, tubes) |
| `topOutline` / `frontOutline` | `corners/minmax` of the outline seen from +Y / from -Z: square 4/0.71, hexagon 6/0.8, octagon 8/0.92, round ~1.0, 5-star 5/<0.6 |
| `topSlopeXZ` | Fit of top height vs X,Z. Ramps: ~0.9 on one axis (sign = the side that is high) |
| `taperTopBottom` | Width at 85% vs 15% height. 0.00/1.00 + slope = ramp; 0.15/0.85 = pyramid/cone; equal = prism |

## Families

| Family | Count | Typical keys |
|---|---|---|
| Box | ~45 | SQ025 sharp cube, SQ010–SQ029 bevel variants, SQ219–SQ221 rounded cubes (smooth), EK066/EK078/EK079 |
| Wedge | ~41 | SQ189 straight ramp, SQ190–SQ208 / SQ385–SQ406 curved ramps (all **rise to local +Z**), SQ204/SQ402 cove corners |
| Pyramid & Cone | ~75 | SQ005–SQ009 square frustum→pyramid, SQ057–SQ068 N-sided pyramids/frustums, SQ262–SQ273 smooth cones/bullets, EK036–EK043 cones |
| Cylinder & Prism | ~71 | SQ052–SQ056 low-poly discs, SQ074–SQ083 barrels & prisms, SQ129–SQ138 cylinders, SQ186 cylinder, EK032 disc, EK044 cylinder |
| Sphere & Gem | ~48 | SQ118 dome, SQ119 bowl, SQ124–SQ128 low-poly spheres, SQ362 smooth dome, SQ423 diamond, SQ421 egg, SQ425 bell, EK031 geodesic |
| Ring | ~56 | SQ102/SQ103 thin flat rings, SQ105 donut, SQ111–SQ114 polygon rings, SQ157/SQ350 square frames, EK053–EK059 |
| Tube | ~68 | SQ031–SQ048 square/polygon tubes, SQ032/SQ203 cube with round hole, SQ145/SQ153 round tubes |
| Arch | ~48 | **SQ348/SQ349 door slab (portal shape)**, SQ167–SQ171 tombstones, SQ096–SQ099 half torus, SQ092–SQ095 half rings, SQ089–SQ091 quarter pipes, SQ308–SQ310 half-pipes |
| Star | ~33 | SQ139–SQ148 5-point star prisms, SQ154–SQ164 star tubes, SQ426–SQ431 4-point sparkles, EK098 flat star |
| Inverted | ~17 | SQ085/SQ301 room box, SQ087/SQ303 sky sphere, SQ088/SQ304 dome, SQ305/SQ306 tunnel/round room (faces point inward) |
| Nature | ~49 | SQ411–SQ416 / SQ436–SQ441 boulders, SQ407–SQ410 rocky ground patches, SQ417 rock spire, EK001 tree, EK017/EK018 palm leaves, EK083 crystal, EK086 grass, EK099 cactus, EK101 trunk |
| Misc | ~10 | SQ418 zero-thickness plane, SQ419 bent sheet, EK085 doge, EK106 crown |

## Best picks per job (verified in the Unwrap lobby build, 2026-11-05)

| Job | Use | How |
|---|---|---|
| Rounded portal / door arch | SQ349 frame + SQ348 glowing inset (+ a second SQ348 as ForceField shimmer) | Stand up with `* CFrame.Angles(math.rad(-90),0,0)`; Size = (width, depth, height) |
| Gable roof | 2 × SQ189 straight ramps, the back one turned 180° about Y; same ramps in white, +0.55 up, as snow | Ramp rises to +Z: front half sits at -Z/2 and rises to the ridge |
| Low-poly pine | SQ138 trunk + 3 × SQ061 octagon pyramids (green) + 3 smaller white SQ061 as snow tips | See recipes.md |
| Big Christmas tree | 4 × SQ062 tiers + white tips, SQ126 beads on a spiral (neon garland), SQ126 ornaments, SQ139 star stood up | Star prism outline lies in XZ: stand it up like an arch |
| Mountains | SQ413–SQ416 / SQ440–SQ441 scaled 70–110 wide, Slate grey + the same mesh in white at 70% size raised 24% as snow cap | CanCollide off, outside the walls |
| Snow on things | SQ362 smooth dome (flattened) on posts, signs, mounds | Size Y small (0.6–1.1) |
| Posts / pillars | SQ137 octagon prism, SQ219 rounded cube | |
| Neon rings on pads | SQ102 thin flat ring | Lies flat (hole along Y) |
| Presents | SQ219 rounded cube + two thin Foil parts + SQ105 donut bow stood up | |
| Floor pads (touch zone visual) | SQ219 thin + SQ358 thin square frame in neon | |
| Gems / goods / pickups | SQ126 icosphere, SQ423 diamond, SQ139 star, EK094 gem | |
| Sky dome / room interior | SQ303 / SQ301 (inverted faces) | Scale huge, camera inside |
