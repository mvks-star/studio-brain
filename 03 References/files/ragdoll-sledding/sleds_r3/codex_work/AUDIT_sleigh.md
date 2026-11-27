# Audit — Sled 9: Santa's Sleigh (Route A+)

Source sheet: `refs/02_sleds_6-10.png`, fourth column. Crops are in `refs/crops/`.
Build views are the side and top crops; the 3/4 hero is held out for the final check.
Front is the curled end at screen-right in the side crop; in world space that is -Y.
Canonical Roblox scale is 1 unit = 1 stud, origin at bottom-centre, Z up.

## Measured anchors and ratios

| Measurement | Reference pixels | Build value |
|---|---:|---:|
| Overall length, side gold bbox | 251 px | 7.50 studs |
| Overall width, top gold bbox | 146 px | 4.36 studs (0.58 L) |
| Overall height, side gold bbox | 125 px | 3.73 studs (0.50 L) |
| Red body length / total length (side) | 214 / 251 = 0.85 | 6.38 studs |
| Red body height / total height (side) | 84 / 125 = 0.67 | 2.50 studs |
| Body/deck width / total width (top) | 121 / 146 = 0.83 | 3.62 studs |
| Runner rail centre height / total height | approx. 13 / 125 | 0.39 studs |
| Seat clear width / total width (hero/top) | approx. 0.63 | 2.75 studs |
| Seat length / total length (top) | approx. 0.42 | 3.15 studs |
| Scroll-trim band / total height | approx. 0.09 | 0.34 studs |

Colours are measured from the crop after sRGB conversion and quantized to the nearest stable pixels:
body red `#c82020`, recessed red `#980008`, seat dark red `#700008`, trim gold `#e8d090`,
trim shadow `#9a6418`, background `#e8e8e8`.

## Parts → builder → colour cell

| Part | Builder | Cell | Notes |
|---|---|---|---|
| S-shaped side body | `sweep(outline, depth, axis='y')`, rotated into Y/Z | body_red | Classic S side outline; mirrored across X |
| Curved red deck | `sweep(footprint, depth, axis='z')` | body_red | Rounded/tapered footprint |
| Red seat cushion | `grid_box` | seat_red | Separate volume, proud of deck |
| Bent seat back | `grid_box` + `bend(axis='x')` | seat_red_dark | Back curves away from seat |
| Gold body-edge trim | `sweep` side strip | gold | Follows outer S contour |
| Gold trim loops | `kit.handle_arc` chains in Y/Z | gold | Three visible scroll loops per side |
| Gold runners | `sweep` Y/Z outline | gold | Long rails, front curls rise up and back |
| Runner shadow strips | `sweep` | gold_dark | Narrow underside contrast |
| Scroll loops between body/runners | `kit.handle_arc` | gold | Two per side, geometry not paint |
| Runner struts | `prism` | gold_dark | Four short supports |
| Rear/seat finial | `kit.handle_arc` | gold | Small curl at rear edge |

## Signature details (must be present)

1. Red S-shaped body side outline.
2. Gold curled scroll trim along the body edge.
3. Gold runners with front curls rising up and back.
4. Small gold scroll loops between body and runners.
5. Red seat cushion with a bent red back.

Symmetry: mirror X for body, trim, seat, runners and struts. Scrolls are paired across X.
Glow: none; all cells are opaque painted materials.

Inference: rear curvature and the hidden underside are inferred symmetrically from the side/top
views; the held-out hero controls the final visual check.
