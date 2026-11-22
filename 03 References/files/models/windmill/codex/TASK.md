# Task: Blender Python script for a low-poly stone foundation ring

Write ONE file `stones.py` in this folder. It will be pasted into Blender 5.3 (bpy + bmesh only, no add-ons, no file I/O). No comments in the code. Do not run Blender yourself.

## Scene facts
- Collection `Windmill` exists. Object `Foundation` = octagonal prism (mortar core), centered at origin, z from 0.0 to 1.25, flats at distance RF = 4.158 from the center. Faces of the octagon: face k (k = 0..7) has outward normal angle a = 45*k degrees (k = 6 faces -Y = the front of the building).
- Door gap: on face k = 6 leave NO stones where world |x| < 1.45 (a door stands there).
- Delete every existing object whose name starts with `Stone_` before building.
- Materials: reuse or create `StoneA`, `StoneB`, `StoneC`, `Mortar`. Set colors (sRGB 0-255, convert to linear for `diffuse_color` and Principled Base Color):
  - StoneA dark 109,102,92 (pick ~36 %), StoneB mid 143,134,123 (~40 %), StoneC light 164,155,142 (~24 %).
  - Mortar 96,89,79 and assign it to `Foundation` (joints between stones show this core).

## Measured from the reference (ffmpeg, side view, 20 px = 1 unit)
- Band height 1.35 units total in the reference; here use exactly z 0.0 .. 1.25.
- Exactly 2 rows. The boundary between rows is WAVY (random height per stone, +-0.08), not a straight line.
- Top edge of the top row is perfectly FLAT at z = 1.25 (flush line). Bottom row sits flat on z = 0.0.
- Stone width along the face: 0.75 .. 1.5 units (random), about 2-4 stones per row per octagon face (face length = 2*RF*tan(22.5 deg) = 3.445).
- Joint (gap) between neighbouring stones: about 0.08-0.12 units, so the mortar core is visible between stones.
- Stones are NOT rectangles: each stone outline is an irregular convex polygon with 5 to 7 corners (random count), sides slightly slanted, neighbouring stones should roughly follow each other's edges (like a Voronoi / crazy-paving pattern), so the wall looks chaotic, not like bricks.
- Stones are almost flush: back face at distance RF (touching the core), front face at RF + 0.14 .. 0.20 (random per stone). Front face flat.
- Rounding: bevel ONLY the edges around the FRONT face (the visible outline), 2 segments, width ~0.05. Do NOT bevel the back face or the side edges that go into the core. (bmesh.ops.bevel on the front-face boundary edges is fine; do not use a Bevel modifier.)

## Construction hint (you may do better)
For each face k: work in a 2D (u, z) strip, u in [-1.722, 1.722]. Generate the row boundary as a wavy polyline, cut each row into cells with slightly slanted cuts, add 1-3 extra random corner points on cell edges to get 5-7 corners, shrink each cell polygon inward by half a joint, then extrude it along the face normal from RF to RF+depth and map (u, z) to world: P = n*r + t*u + (0, 0, z) with n = (cos a, sin a, 0), t = (-sin a, cos a, 0). Keep polygons convex. Corner of the octagon: just stop cells at the face ends (u = +-1.722 minus half a joint).

## Output requirements
- Name objects `Stone_<k>_<row>_<i>`, link them to collection `Windmill`, flat shading.
- Deterministic: `random.seed(7)`.
- Total triangles for all stones under 3500.
- At the end set `result = {"stones": count, "tris": tris}`.
