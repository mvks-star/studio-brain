---
type: source
tags: [snapshot, blender-image-to-3d]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/blender-image-to-3d/references/lpm-rules.md"
---
> Снимок `rstudio-skills/blender-image-to-3d/references/lpm-rules.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[blender-image-to-3d]] · Репозиторий: [[rstudio-skills]]

# LPM rules (route A+) — taken from ozanzeng/blender-LPM-skill (MIT), approved by the owner 27.11

Use these for every low-poly prop, vehicle (sleds), building and map piece. Tools: `scripts/lpm.py`,
`scripts/lpm_kit.py` (vendored, MIT, `references/LPM_LICENSE.txt`), `scripts/bl_compare.py`, `scripts/bl_qa.py`.

## 1. Audit table BEFORE any code (skipping it is the #1 cause of bad models)
| Field | Write |
| --- | --- |
| Object + real size | one anchor in studs/metres (e.g. sled 6 studs long) |
| Camera of each reference | ortho front/side/top/back or 3/4 + elevation |
| Parts, top-down | 6-20 rows: part -> builder (`box/grid_box/prism/lathe/sweep/plate` or `kit.*`) -> colour cell |
| Proportions | ratios measured on the references (runner length = 1.1 x deck), then converted to size |
| Signature details | 3-6 details the object is recognised by (curl, flame, crystals, rope, handles). Each one MUST exist in the model; a model without them fails even with IoU 0.95 |
| Symmetry | mirror X? radial? |
| Glow | which parts glow (-> Neon material) |

## 2. Builders: pick by shape, never "everything from boxes"
- Round / revolved (disc, saucer bowl, tube/torus profile, dome, nose cone, barrel, wheel): `lathe(profile=[(r, z)...], segments)`.
- Flat outline with thickness (runner, fin, blade, plate, curl seen from the side): `sweep(outline, depth, axis)`.
  axis="y": outline is (x, z), thickness along Y. axis="z": outline is (x, y) footprint, extruded up.
  Long things along the sled's length must be drawn along the length axis (front = -Y).
- Curved bar (runner curl, handle, ring segment, sleigh scroll): `kit.handle_arc(radius, thickness, arc_deg, plane, flip)`;
  check its orientation in the review render the first time (chord along +Z for plane "xz", bulge +X).
- Bent plate (seat back, toboggan front, shield): `grid_box(nx=6-10)` + `bend(radius)`; tapers: `taper`.
- Organic stand-ins: `kit.blob` (ellipsoid), `kit.wedge` (muzzle/beak/edge), `kit.limb`; flames: `kit.flame` (crossed spikes).
- Repeats: `kit.ring_of`, `kit.rivets`, `mirror_x`. Two colours on one part: `paint(part, cell, where=lambda c, n, i: ...)`.

## 3. Style rules
- Flat shading, no subdivide. Facets: rivet/peg 6, grip/rod 8, dome/disc/bowl 8-12, wheel/big ring 10-16.
- Spend triangles where the outline changes; flat areas are single quads.
- **No coplanar faces between parts**: sink >= 2 mm (0.002 m / 0.01 stud) or stand proud >= 2 mm, else black seams.
- Neighbouring parts contrast; every colour has a darker pair for undersides and recesses (cheap AO).
- Symmetry only by mirror. Real size. Base on z = 0.

## 4. Budgets (Roblox, per model, triangles)
small prop 200-800 · sled / vehicle 800-2000 · furniture 400-1200 · building / map module 1000-5000 · hero 3000.
Over budget: drop a facet ring or merge parts, never "a bit over".

## 5. Loop
brief -> audit table -> recipe (parameters at the top, rerunnable) -> render all reference views -> bl_compare ->
fix **one cause per round** (the part with the biggest red/blue area) -> max 3 rounds; more than 5 means the part list
is wrong: redo the audit table.

## 6. Checks
- `bl_compare` per view: IoU (gate from SKILL.md hybrid section), `aspect_diff`, `centroid_offset`, `band_max_err`.
  `raw=True` when the render uses the reference's exact camera and frame: bbox normalisation hides a 2 % offset.
- **Held-out view**: keep one reference (usually the hero 3/4) out of building; score and show it at the end. Fitting
  4 views can still look broken at 45 degrees.
- Reference types: generated views IoU >= 0.85 / aspect <= 5 %; hand ortho >= 0.90 / <= 3 %; 3/4 only >= 0.75 + all parts/colours.
- `bl_qa.gates(...)`: budget, transforms applied, base z=0, no empty slots, no degenerate faces, no loose verts;
  warns on non-manifold, multi-material static meshes, pivots outside bounds.
- `bl_qa.review(...)`: EEVEE hero 3/4 + 8-frame turntable with shadows -> this is what the owner reviews
  (FLAT workbench renders hide thin parts and seams). Never accept from one flattering view.

## 6b. Two renders, two jobs
- Gates: `bl_qa.ortho_views(target, out, name, views=("side","top"), side_from="-X")` — transparent, flat, silhouette
  only; feed these to `bl_compare`. Match the reference orientation (front on the right of the side view -> side_from="-X").
- Owner review: `bl_qa.review(...)` (EEVEE, shadows, turntable). Never feed review renders to `bl_compare`.
- Crops from a multi-object sheet: remove fragments of neighbouring objects before measuring.
- Complex ornate objects (scroll sleigh, crystal body) need one reference image per view (1024 px+); a 250 px cell
  of a 5-object sheet is too coarse. Start a batch only after one worked recipe of that kind passes.

## 7. Delivery for Roblox
`objs, rep = lpm.finish_roblox(name, parts, P, budget, moving={"Wheel_L": ([parts], pivot)})` -> one mesh per colour cell
+ moving groups with origin on the pivot, collection `<name>GameReady`; `lpm.export_roblox(objs, path)`.
Cells with emission become `<cell>_Neon` materials: set Material = Neon in Studio (glow for neon strips, flames,
crystals). A box collider is a separate invisible part in Studio, not part of the visual mesh.

## 7b. Save everything in the vault
Recipe scripts, FBX, blend, compare sheets, review renders -> `studio-brain/03 References/files/<game>/models/` and push
after every stage (owner works from two PCs).

## 8. Lessons from ozanzeng
- Never round-trip a mesh through OBJ/FBX between build steps (axis swap: "texture on the wrong side").
- Mirror with a mirror copy/modifier; never union a shape with its mirror (inflates it).
- When a generated view contradicts the concept, the concept wins.
- Four views are enough for boxy props; figures (animals, faces) need 8-16 angles or hand modelling.
- Reference prompt wording for Gemini: "Orthographic <VIEW> view of exactly this same object, no perspective. Keep the
  identical design, proportions, materials and colors. Centered, whole object visible, plain background, no ground
  shadow, no text."
