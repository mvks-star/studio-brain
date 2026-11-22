# Feedback on stones.py (pass 1) — fix these, keep everything else from TASK.md

Result of pass 1 in Blender: 46 stones, 2008 tris. Compared with the reference side view (ffmpeg zoom):

1. Stones still read as rectangular bricks. Reference stones look like flat rounded pebbles / crazy paving:
   - Every corner of the cell outline must be CHAMFERED (cut each corner into 2 points, cut length 0.06-0.12, random per corner), so outlines have 6 to 9 corners and look rounded.
   - Side edges of cells must slant more: move each vertical cut point independently at the bottom and at the top by +-0.15 (not almost vertical).
   - Add a slight random bulge (0.02-0.05) to the middle of the long top/bottom edges, so stones are not straight-edged.
2. Smaller and more stones: 4 stones per row per face on normal faces (widths 0.7-1.1). On the door face (k = 6) split each side segment (from +-1.45 to +-1.722 is narrow) into one stone per row as now, fine.
3. Vertical joints of the two rows must NOT line up (stagger the top row cuts by about half a stone relative to the bottom row).
4. Joints are lighter than stones in the reference: set Mortar to 176,167,152 (sRGB). Joint width 0.09-0.13.
5. Keep: flat top at 1.25, bottom at 0, wavy row boundary, front-only bevel (2 segments, 0.05), depth 0.14-0.20, door gap |x| < 1.45 on face 6, tris under 3500, random.seed(7), result dict.

Rewrite stones.py in place. Print DONE and the line count when finished.
