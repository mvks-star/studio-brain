# Toboggan audit table (Route A+)

| Field | Measured / inferred decision |
|---|---|
| Object + real size | Sled_Toboggan, 6 studs long (front curl to rear), width inferred from top crop at about 2.08 studs; origin bottom-centre; Z up; front -Y. |
| Cameras | `toboggan_side.png`: orthographic side, front curl on image left; `toboggan_top.png`: orthographic top, front curl at image top; `toboggan_hero.png`: held-out 3/4, perspective/concept only. |
| Parts, top-down | 1 plank/curl -> traced `tr.sweep_x`, wood light/dark; 2 seat deck -> traced side region plus cross-width plate, wood light; 3 three pairs of side-edge legs -> traced/placed, wood dark; 4 four cushion pads -> stepped/tapered boxes, red; 5 two side ropes with three hanging loops -> `tr.curve_tube`, gold; 6 curl/edge dark underside -> second traced sweep / dark wood. |
| Proportions | Length = 6.0; width/length ~= 0.347 from top crop; side silhouette height/length ~= 0.272; deck top ~= 0.70L above ground; cushion top ~= 0.84L; curl outer radius ~= 0.18L; deck occupies ~= 0.63L after curl; 4 cushions each ~= 0.18L long with ~= 0.02L gaps; legs at ~= 0.30L, 0.57L, 0.84L along rear section. |
| Signature details | Full-width open front curl with visible hole; raised slat/deck over three leg pairs; four red cushion pads; gold rope in three sagging loops on both sides; warm light/dark wood contrast. |
| Symmetry | Mirror across X for legs, cushions, and ropes; plank/curl is full-width sweep. |
| Glow | None. |
| Inferred dimensions | Cross-section thicknesses and exact leg width inferred from hero: plank 0.12, deck 0.14, legs 0.12 x 0.14, cushions 0.18 high; front/back views absent. |
| Budget | <=1200 triangles. |
| Gate | `bl_compare` on side >=0.90, top >=0.88, aspect diff <=0.05; `bl_qa.gates` PASS; hero held out for review only. |

The side/top masks are traced from the supplied crops; no silhouette coordinates are hand-entered.
