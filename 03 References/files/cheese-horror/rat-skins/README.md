---
type: reference
tags: [cheese-horror, 3d, blender, skins, christmas]
status: delivered
updated: 2026-12-05
---
# Cheese Horror: Christmas rat skins (Gingerbread, Santa, Elf, Snowman)

Built 2026-12-03 with the `blender-image-to-3d` skill (background Blender 5.3). Source: the owner's `Mouse.obj` + `Default1_diff.png` (the game's Default rat, exported from Studio) and the concept sheet `ref/concept_sheet.png`.

## Files
| Skin | Mesh (Import 3D) | Texture | Tris |
|---|---|---|---|
| Gingerbread | `exports/RatSkin_Gingerbread.obj` (+ `.fbx`) | `textures/RatSkin_Gingerbread.png` | 1158 |
| Santa | `exports/RatSkin_Santa.obj` (+ `.fbx`) | `textures/RatSkin_Santa.png` | 2798 |
| Elf | `exports/RatSkin_Elf.obj` (+ `.fbx`) | `textures/RatSkin_Elf.png` | 1426 |
| Snowman | `exports/RatSkin_Snowman.obj` (+ `.fbx`) | `textures/RatSkin_Snowman.png` | 2298 |

- Same coordinates and axes as `Mouse.obj` (re-import check: bottom z 3.70 and length 13.44–19.92 match the base).
- One mesh and one 1024 px texture per skin, as a Roblox MeshPart needs.
- Compare sheet: `review/all_cmp_final.png` (concept | hero 3/4 | front | back).
- Build scripts (rerunnable): `build/02_skins.py -- all`, `build/03_roundtrip.py`.

## In the game (after the owner imports)
1. Import 3D each OBJ, then set the MeshPart's `TextureID` to the uploaded PNG.
2. Name the MeshParts `Skin11`–`Skin14` (or any id) and put them in `ReplicatedStorage.RatSkins` with attribute `FacingYaw = 0`, the same as Default; the mesh faces the same way.
3. Add them to `ItemsConfig.RatSkins` (price, Limited, Christmas).
4. **Snowman:** the carrot makes the bounding box 12.5 % longer, and RatFactory fits skins by length (Size.Z), so the snowman would come out smaller and shifted back. Give the skin attribute `FitLength` (the body length without the carrot) and teach `RatFactory.ApplySkin` to use it (Claude, when wiring).

## Deviations (honest)
- The concept rats have a bigger head and a chubbier body than the game's base mesh. The base mesh was kept so the skins fit the rig and every existing skin's size.
- The backs are inferred (the concept shows only the 3/4 front): the Santa coat back is plain red, the Elf tunic back is green, Gingerbread has icing waves round the back, and the Snowman scarf wraps round the back.
- The concept's black outlines and toon shading are a render style, not part of the model. The game's lighting decides the look.

## v5 Santa — replicate pass (2026-12-05)
Skills: `blender-image-to-3d` (the build) + `replicate-mode` (frozen front gate). Reference: `ref/tt_santa_front.png` (the turnaround front view).
- **Gate:** `build/07_front_cam.py`, a fixed front ortho camera registered to the reference (set once and never refit), plus `build/08_sil_gate.py iou` (silhouette IoU on the same canvas; the render is dilated 2 px for the reference's black outline). Reproducibility: rebuilding v4 gave 0.877 vs 0.878.
- **Rounds (one cause each):**

| Round | Change | IoU | Kept |
|---|---|---|---|
| v4 | — | 0.866 | — |
| R1 | ears tilted 40° outward, size ×1.3 | 0.838 | no |
| R2 | ears ×1.0, no tilt | 0.885 | yes |
| R2b | ears ×1.1, tilted 25° | 0.873 | no |
| R3 | white beard instead of the collar ring | **0.897** | yes |
| R4 | beard as a shell projected onto the chest (it floated like a plate in 3/4) | 0.897 | yes (3/4 by eye) |

- **Rebuild:** `EAR_SCALE=1.0 BEARD=1 blender --background --python build/02_skins_v2.py -- Santa`. Without the variables you get v4; the other skins are unchanged.
- **Bounding box unchanged** (6.01 × 6.93 × 4.10), so the RatFactory fit stays the same.
- **Sheets:**
  - `review/v5_santa_views_vs_ref.png`: the turnaround on top, ours below;
  - `review/v5_santa_rounds_front.png`;
  - `review/v5_santa_front_diff.png`: red = reference only, blue = ours only.
- **Remaining deviations:**
  - the hat is wider at the top (band 0 +21 px: our pompom hangs beside the brim, the reference has it on the tip);
  - the bottom is wider and rounder (band 9 +14 px);
  - the head is narrower at eye level (−12 px);
  - the reference has a white fur strip down the coat front and separate sleeves on the arms, ours shows a grey belly.

  Next rounds if needed: the hat, then the bottom.
