# Feedback on stones.py (pass 2) — owner review. Fix these, keep everything else.

Pass 2 result: 60 stones, ~4080 tris, the pebble shapes are good. Two problems from the owner's close-up:

1. Empty gaps at the octagon corners. Each face stops its cells at u = +-HALF_FACE minus half a joint and the chamfers cut more, so at every one of the 8 corners there is a wide empty vertical strip of bare core. Fix: add CORNER STONES.
   - For every corner (between face k and face k+1) and every row, build one stone that wraps the corner: its outline lives on both faces (the part on face k from u = HALF_FACE - w1 to the corner, the part on face k+1 from the corner to u = -HALF_FACE + w2, w1 and w2 random 0.25-0.45). Build it as one closed mesh bent at the corner (front surface = two planar quads/polygons meeting at the corner line), extruded inward to the back radius like the others, bevel only the visible front outline.
   - Shorten the regular cells on each face so they end a normal joint (0.09-0.13) before the corner stones. Result: no vertical strip at corners, only normal joints.
   - Stagger: corner stones of row 0 and row 1 have different w1/w2.
   - Skip corner stones next to the door gap only if they would cross |x| < 1.45 on face 6 (they won't; face 6 corners are at |x| = 1.722).

2. Stones look like they hang in the air / are glued on. Embed them into the building:
   - Back face of every stone at RF - 0.25 (inside the core), front face at RF + 0.10 .. RF + 0.15.
   - Make the mortar core almost flush so joints look filled, not deep: set `Foundation` scale x,y so its flats are at RF + 0.05 (current flats at RF = 4.158 with scale 0.9; compute the new scale = 0.9 * (RF + 0.05) / RF, keep z scale 1). Joints then read as shallow mortar lines between stones.
   - Keep the top flat at z = 1.25 and bottom at 0.

Keep: random.seed(7), front-only bevel (2 segments, 0.05), door gap |x| < 1.45 on face 6, mortar color 176,167,152, stone colors and weights, tris under 4500, result dict.
Rewrite stones.py in place. Print DONE and the line count.
