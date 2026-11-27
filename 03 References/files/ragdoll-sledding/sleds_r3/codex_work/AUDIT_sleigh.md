# Audit — Sled 9: Santa's Sleigh (Pilot 2, Route A+)

Source: the supplied 1024 px orthographic views in `refs/views/`.
Build views are side, top, front and back; the 3/4 hero in `refs/crops/sleigh_hero.png` is held out.
The side view has the front curl on screen-right; the top view has the front at screen-top.
Canonical Roblox scale is 1 unit = 1 stud, front = -Y, origin at bottom-centre, Z up.

## Measured anchors and ratios

| Measurement | Reference pixels | Build value |
|---|---:|---:|
| Overall length, side gold bbox | 860 px; L/H = 1.784 | 7.50 studs |
| Overall height, side gold bbox | 482 px | 4.20 studs (side anchor) |
| Overall width, top gold bbox | 445 px; W/L = 0.525 | 3.94 studs (top anchor) |
| Front-view bbox ratio | 576/656 = 0.878 | predicts 3.69/4.20; ref is 7% narrower |
| Back-view bbox ratio | 570/640 = 0.891 | predicts 3.74/4.20; ref is 6% narrower |
| Red body / gold bbox, side | 665/860 = 0.773 | 5.80 studs |
| Red body / gold bbox, side height | 323/482 = 0.670 | 2.81 studs |
| Body/deck width / gold width, top | 440/445 = 0.989 | 3.90 studs |
| Runner rail and curl band | lower 20% of side height; curl reaches 42% | rail z≈0.20, front curl z≈1.75 |
| Seat clear width / total width, top | approx. 0.61 | 2.40 studs |
| Seat depth / total length, top | approx. 0.36 | 2.70 studs |
| Gold trim band / total height | approx. 0.07 | 0.29 studs |

Colours are measured from the crop after sRGB conversion and quantized to the nearest stable pixels:
body red `#c82020`, recessed red `#980008`, seat dark red `#700008`, trim gold `#e8d090`,
trim shadow `#9a6418`, background `#e8e8e8`.

## Parts → builder → colour cell

| Part | Builder | Cell | Notes |
|---|---|---|---|
| S-shaped red side body | `sweep(outline, depth, axis='y')`, rotated into Y/Z | body_red | one traced concave panel per side |
| Red floor/deck | `sweep(footprint, depth, axis='z')` | body_red_dark | rounded footprint, sunk under side panels |
| Two red side panels | mirrored `sweep` | body_red | separate side thickness, no flat boxes |
| Tall rear red panel | `grid_box` + `bend(axis='x')` | body_red_dark | back view reads as one broad panel |
| Gold body-edge trim | short `sweep` ribbons | gold | follows top S and lower body edge |
| Gold scroll trim | `kit.handle_arc` + side sweep ribbons | gold | back and front curls are geometry |
| Two gold runners | `sweep` side outline | gold | long rail with large front curl |
| Runner underside edge | `sweep` | gold_dark | readable contact shadow strip |
| Three under-body scrolls per side | `kit.handle_arc` chains | gold | visible in side and hero |
| Cross bars/struts | `prism` + `grid_box` | gold_dark | supports the runners and back |
| Front gold roll | `prism` cylinder | gold | across front panel, curled ends |
| Seat cushion + bent back cushion | `grid_box` + `bend` | seat_red / seat_red_dark | flat R15 seat area |

## Signature details (must be present)

1. Red S-shaped body side outline.
2. Gold curled scroll trim along the body edge.
3. Gold runners with front curls rising up and back.
4. Small gold scroll loops between body and runners.
5. Red seat cushion with a bent red back.

Symmetry: mirror X for body, trim, seat, runners and struts. Scrolls are paired across X.
Glow: none; all cells are opaque painted materials.

Inference: the front/back width conflict is accepted from the task brief: build to side+top
anchors and report the 6–7% front/back mismatch. Hidden underside and exact back curvature are
inferred symmetrically; the held-out hero controls the final visual check.
