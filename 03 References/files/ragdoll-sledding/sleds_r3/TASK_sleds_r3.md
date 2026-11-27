# TASK — Ragdoll Sledding: 10 sleds, round 3 (route A+ / LPM)

Work folder = this folder (inside the vault, the owner works from two PCs: everything you make stays here).
Rounds 1-2 failed visually: boxes instead of curves, signature details painted away (no saucer bowl, no tube hole,
no sleigh scrolls, no rocket flame, dark Aurora without glow). Round 3 rebuilds ALL 10 sleds from scratch with the
route A+ toolkit. Do not look for old models.

## Read first (after BLENDER_BASE.md)
- `%USERPROFILE%\.claude\skills\blender-image-to-3d\references\lpm-rules.md` (mandatory method)
- `%USERPROFILE%\.claude\skills\blender-image-to-3d\references\roblox-lessons.md`
- Toolkit: `%USERPROFILE%\.claude\skills\blender-image-to-3d\scripts\lpm.py`, `lpm_kit.py`, `bl_compare.py`, `bl_qa.py`
  (`sys.path.insert(0, <scripts>)`, `import lpm, lpm_kit as kit`; in background Blender `lpm.reset()` is fine).

## References
- `refs/01_sleds_1-5.png` (1376x768): columns left->right = 1 Cardboard, 2 Wooden, 3 Saucer, 4 Toboggan, 5 Tube.
- `refs/02_sleds_6-10.png` (1376x768): 6 Bobsled, 7 Turbo, 8 Rocket, 9 Sleigh, 10 Aurora.
- Each column: row 1 = **3/4 hero (HELD-OUT: do not build from it, only score/show at the end)**, row 2 = side view,
  row 3 = top view. Approx rows: hero y 30-260, side y 320-450, top y 460-760; columns ~275 px wide. Crop each view
  with numpy/ffmpeg by its own mask, save crops in `crops/`.
- Side and top are the build views. Front of every sled = -Y; side view in the sheet has the front on the RIGHT for
  sheet 01 (curls on the right) — check each and write it in the audit table.

## Sizes and delivery (Roblox, 1 unit = 1 stud)
- Length: sleds 1-5 = 6 studs (Cardboard box 4.5), sleds 6-10 = 7.5 studs. Width/height from the reference ratios.
- Seat: flat area for a seated R15 character. Write `seat_point` (x, y, z in studs, origin = bottom centre) per sled
  into `manifest.json` together with tris, IoU side/top/hero, materials.
- Budget per sled: tiers 1-5 <= 1200 tris, tiers 6-10 <= 2000 tris.
- Delivery: `lpm.finish_roblox("Sled_<Name>", parts, P, budget)` -> `lpm.export_roblox(objs, "models/Sled_<Name>.fbx")`.
  One mesh per colour, glow cells with emission -> `<cell>_Neon`. Save `models/sleds_r3.blend` after every sled.
- Review: `bl_qa.gates(...)` must PASS; `bl_qa.review(...)` -> `review/<name>_hero.png` + `_turntable.png`.

## Signature details (each MUST be geometry; a sled without them is not done)
| # | Sled | Builders (hint) | Signature details |
|---|---|---|---|
| 1 | Cardboard | box walls (thin), flaps = thin boxes rotated open | 4 open flaps at different angles, rope handle loop (`kit.handle_arc` chain), 2 sticker labels (red, green) |
| 2 | Wooden | slats = boxes, runners = `sweep` side outline | 4 slats with gaps, red legs, gold runners with **front curl** (handle_arc), curl reaches above deck |
| 3 | Saucer | `lathe` bowl profile (rim up, dish inside) 16 segs | **bowl** (raised rim + inner dish, lighter red inside), 4 yellow D-handles on the rim |
| 4 | Toboggan | deck `grid_box`+`bend` for the front, `sweep` side rails | big **front curl** rolled back over the deck, red cushion in 3 pads, gold side rope (zigzag), runners |
| 5 | Tube | `lathe` torus (circle profile offset from axis) 16x8 | real **hole** (see-through), 2 red handles, white snowflakes as thin geometry decals (6-arm, few tris) |
| 6 | Bobsled | hull `lathe`/loft, cockpit cut-out | green hull with rounded nose, open cockpit with tan seat, red/gold side stripe, number plate "25" area (plate only), gold runners |
| 7 | Turbo | wedge hull `sweep`, fins `sweep` | orange arrow hull, **rear spoiler** on 2 posts, 2 side fins, gold exhaust cylinders, blue windshield |
| 8 | Rocket | body `lathe` (nose cone -> body -> nozzle) | silver body, red seat in cockpit, **big rear nozzle + flame** (`kit.flame`, flame cells with emission -> Neon), dark tail fins, runners on struts |
| 9 | Sleigh | body side `sweep` (classic S outline), seat back bent | red body with **gold curled scroll trim** and **gold scroll runners** curling up at the front (handle_arc chains), red seat |
| 10 | Aurora | faceted hull `sweep`/`wedge`, crystals = `prism`/`wedge` tapered | dark crystal body, **crystal spikes** cluster at the back, **glowing cyan + purple strips** (emission -> Neon), glowing cyan runners |

## Gates per sled
IoU side >= 0.85 and top >= 0.85 (bl_compare, fit by height), aspect diff <= 5 %; held-out hero shown side-by-side with
our hero render (number optional, picture required); all signature details present (tick them in the report);
`bl_qa.gates` PASS. Max 3 rounds per sled, one cause per round. Then next sled.

## Report
`codex_work/REPORT_sleds_r3.md`: table sled | tris | IoU side | IoU top | aspect | details ticked | notes.
Sheet `codex_work/sleds_r3_sheet.png`: for each sled hero ref | our hero | side ref | our side.
Plus LESSONS and SKILL_UPGRADES files as BLENDER_BASE says.
