---
type: source
tags: [snapshot, roblox-map-builder]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-map-builder/reference/identify-shapes.md"
---
> Снимок `rstudio-skills/roblox-map-builder/reference/identify-shapes.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-map-builder]] · Репозиторий: [[rstudio-skills]]

# Identifying unnamed meshes (how the catalogue was built)

Mesh packs often import as hundreds of parts all called "MeshPart". You can't read their vertices:
`AssetService:CreateEditableMeshAsync` fails with "no permission to load asset" for meshes uploaded
by someone else. What works is **measure + look**.

## 1. Give every mesh a stable key

- Sort by board/area, then nearest label, then row/column, and set `ShapeKey` (`SQ001`…) as an attribute.
- The display boards' labels (TextLabels in the pack's decor) give a first-guess group by distance.
  It was wrong for ~20% of the shapes: treat it as a hint only.
- **MeshId is the permanent identity**: catalogue by it, so the library can be rebuilt in any place
  (`kit/install-library.luau`). Duplicates happen (SQ289 = SQ083).

## 2. Contact sheets (the "look" half)

- Clone every mesh into a lab far from the map (`x ≈ 2000, y ≈ 300`), normalised so the biggest side
  is 3.2 studs, **orange on a dark plate** (white on sky is unreadable), 8 columns × 4 rows, 5.2 × 5.6 spacing.
- Keep each mesh's display rotation so it looks as the author intended.
- Camera `(cx, 320, cz + 17) → (cx, 300, cz + 0.5)` frames all 32. Read keys by position
  (row-major order); label tiles with SurfaceGui text render late or upside down, and BillboardGuis
  with AlwaysOnTop don't appear in captures.
- Save the screenshots as `catalog/sheets/sheet-NN.jpg`: they're the visual index for later.

## 3. The probe (the "measure" half): `kit/ShapeProbe.luau`

Raycasts against one part in its **local axes**:

- 9×9 top-down grid → fill ratio, top height map → slope fit (ramps) and centre-vs-edge (peaks).
- 72 radial rays in the XZ and XY planes → outline corners and min/max radius:
  square 4/0.71, hexagon 6/0.8, octagon 8/0.92, circle ~1.0, star < 0.6.
- Centre rays along X/Y/Z → holes (rings, tubes, frames).
- Width at 15% and 85% height → taper (frustum, pyramid, bell, prism).
- `classify()` turns that into a first name. Then check the name against the sheet.

## 4. Reconcile (where most errors were caught)

Run a consistency pass over all names vs measurements:

- Named box/cube but `taper = 0.00/1.00` and `|slope| > 0.6` → it's a **ramp** (seen from its tall side it looks like a cube).
- Named wedge but taper 0.3–0.9 with zero slope → it's a **frustum** (seen at an angle it looks like a ramp).
- Two shapes with identical measurements but different names → one name is wrong (diamond vs "UFO").
- Ramp shape: 9 heights along Z at x = 0; mean deviation from the straight line: ~0 straight,
  > +0.1 convex, < -0.1 concave (quarter-pipe).

## 5. Orientation check before mass placement

Place the shape at identity rotation with axis markers, or print **ASCII silhouettes** (front / side / top)
with raycasts (gotchas.md). That is how the pack's arch rule was found: "tombstone", "door slab", half
rings and half torus are **flat profiles in XZ with the rounded end at +Z, extruded along Y**. Stand
them up with `CFrame.Angles(math.rad(-90), 0, 0)`.

## 6. Cataloguing a new pack (checklist)

1. Find the pack's MeshParts; count unique MeshIds.
2. Key them (`XX001…`) as attributes; build the lab; screenshot every page.
3. Probe all; auto-classify; name by eye page by page (fix only what's wrong); run the reconcile pass.
4. Build/extend `ServerStorage.ShapeLibrary/<Family>/<KEY name>` with attributes.
5. Export rows to `catalog/shapes.tsv` (≤ 150 rows per `execute_luau` return; write chunks with the
   Write tool and `cat` them: shell heredocs break on `∩`, `Π`, `^`, so use ASCII names).
6. Regenerate `kit/install-library.luau` from the TSV (awk one-liner in this repo's history).
7. Delete the lab (561 extra meshes made screen captures time out).
