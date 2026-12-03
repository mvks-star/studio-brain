---
type: reference
tags: [cheese-horror, 3d, blender, skins, christmas]
status: delivered
updated: 2026-12-03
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
