---
type: source
tags: [snapshot, blender-image-to-3d]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/blender-image-to-3d/references/modeling-craft.md"
---
> Снимок `rstudio-skills/blender-image-to-3d/references/modeling-craft.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[blender-image-to-3d]] · Репозиторий: [[rstudio-skills]]

# Modeling craft — how artists actually build these shapes (and the code equivalent)

Sources (27.11): full transcript of "Creating A Santa Sleigh In Blender | Full Tutorial" (Chaakoraa, YouTube
wsVveZfz4W0, 53 min); blueprint/reference workflows (all3dp, makeuseof, Packt); hard-surface tips (80.lv);
Blender API docs for Curve (bevel_depth, bevel_resolution, bevel_object). Lesson behind this file: two Codex pilots
guessed outline points by eye and failed (IoU side 0.52-0.59); artists TRACE the reference.

## The artist method for a profile object (sleigh, sled, boat, chair, sign, fence, gate)
1. Reference image as a background in the matching orthographic view (side image in the side view), X-ray on.
2. Start from one vertex/plane and **extrude vertex by vertex along the reference outline** (Ctrl+right-click), add
   loop cuts where the outline bends, fill with F → one flat face = the exact side silhouette.
3. Keep a copy of the inner outline (the inside of the body) for the floor/seat later.
4. Curls on the rim: extrude the top edge separately, bridge edge loops, fill — the curl is part of the traced shape,
   not a primitive stuck on.
5. **Solidify** the side face (thickness), then **Mirror** (often around an empty) for the other side.
6. The body between the sides: take the lower faces of the side panel, duplicate, separate, **extrude along the width
   axis** with mirror clipping → floor/belly that follows the same profile.
7. Inner panel: the saved inner loop, filled, solidified, pushed slightly inward.
8. Runners: traced from their own reference the same way, mirrored; cross bars = 16-sided cylinders without caps.
9. Cushions: cube + subdivision + support loops; tufting = alternate loop cuts scaled out.
10. Only after the shape is right: bevel/subdivision/support loops (the tutorial is high-poly; for Roblox low-poly
    skip subdivision, keep flat shading, use small bevels only where light catches an edge).

## Code equivalent (route A+ tools)
| Artist step | Code |
| --- | --- |
| trace outline over the reference | `lpm_trace.trace(image, colours/tol)` → ordered contour → `simplify(eps)` → `to_units(...)` |
| fill + solidify the side panel | `lpm.sweep(name, outline, thickness, axis="y"/"x")` (concave-safe caps) |
| mirror the side | `lpm.mirror_x` or build at ±x |
| floor/belly following the profile | `lpm_trace.band(outline, z0, z1)` / the lower part of the traced outline swept across the width |
| inner panel | `lpm_trace.offset(outline, -d)` then sweep |
| rim trim / gold edge following the outline | `lpm_trace.curve_tube(points, radius)` (curve with bevel → mesh, no ops) |
| scroll curls | `lpm_trace.spiral(...)` points → `curve_tube` |
| runner with front curl | trace the runner colour from the side view, or path points → `curve_tube` |
| cross bars | `lpm.prism` rotated with `lpm.rotate(part, 90, "Y")` |

## Rules that come from this
- **Never type outline coordinates by eye for a silhouette-defining part.** Trace them from the reference mask.
- The silhouette is decided by the traced side panel; everything else (trim, scrolls, cushions) is added on top.
- Trace each colour region separately when the colours separate parts (red body, gold trim, gold runner).
- Simplify to 20-60 points per outline for low-poly; keep more points where the curvature is high (curls).
- Check the traced outline by rendering it alone over the reference before building anything else.
- Hard-surface tip (80.lv): spend the time in the blockout; Bevel + Weighted Normal for clean shading;
  avoid beveling every edge on a low-poly mesh.
