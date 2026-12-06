---
type: source
tags: [snapshot, blender-image-to-3d]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/blender-image-to-3d/references/roblox-lessons.md"
---
> Снимок `rstudio-skills/blender-image-to-3d/references/roblox-lessons.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[blender-image-to-3d]] · Репозиторий: [[rstudio-skills]]

# Lessons from real runs (Roblox assets) — read before every Blender job

Format: problem → what worked. Newest at the bottom. Rule for adding lines: `claude-setup/LEARNING.md`.

## 2026-11-26 — Ragdoll Sledding (10 sleds, props; Sonnet subagent, then Codex)
- **Models invented without references were rejected by the owner** → never build a model without the owner's
  reference images; grouped sheets are fine (one sheet = several models × 3 views: 3/4, side, top).
- **Blocky primitives (boxes/cylinders) don't read as the cartoony reference** (Sleigh round 1) → trace the
  side and top silhouettes from the reference crops (numpy mask: threshold the light-grey background, per
  column top/bottom pixels → outline polygon, simplify to 40–80 pts), extrude to width, bevel; separate colour
  regions as their own objects. This lifted most sleds to side IoU 0.84–0.89.
- **Sheet crops bled neighbouring objects / clipped the subject** → crop with margin, then check every crop by
  eye before tracing; re-crop when a neighbour shows.
- **No cv2/scipy/Pillow inside Blender** → numpy only (masks, IoU, outlines). Use `scripts/bl_compare.py`.
- **Workbench renders look darker than the reference** → compare in EEVEE with soft key + fill light; take hex
  colours from the reference, not from the render.
- **Thin features (trims, swirls, outline strokes in the AI image) pull IoU down even when it looks right**
  (Sleigh 0.79) → judge thin-detail models by the side-by-side image too, not by IoU alone.
- **Round objects (saucer, tube) built as stretched ovals with handles in the wrong place scored 0.56** →
  read the TOP view first for round items: true circle, handles evenly around the rim.
- **Seat for a Roblox character** → put an Empty `SeatPoint` at the seat centre and write its position into
  the manifest; origin bottom-centre, front −Y, 1 unit = 1 stud.
- **Long agent runs get cut by usage limits** → save the .blend + export FBX after every finished model, and
  append the report line immediately.
- **Two agents in one live Blender (MCP) clash** → one live-Blender agent at a time; parallel agents run
  headless Blender (`blender.exe --background file.blend --python script.py`) on separate files.
- **Codex brief without the skill → Codex ignored bl_compare, gates and game-ready rules (26.11)** → every Codex task .md names `blender-image-to-3d` (gates, `scripts/bl_compare.py`, game-ready), this lessons file and the vault `Low-poly Model Pipeline.md`; owner fixes go back as `FEEDBACK<N>.md` rounds (windmill method).
- **Codex (owner's ChatGPT) is the preferred Blender worker** (owner 2026-11-26) → brief = a task .md in the
  work folder; Codex runs headless Blender (no MCP).
- **Codex run 26.11 (props): IoU was skipped, compares rendered on a dark background, previews showed neighbouring models** → require IoU per model in the brief; render each model alone (hide other collections) on a light-grey background like the reference.
- **Procedural pines from equal discs read as a column, not a tree** → trace the reference side silhouette (cone of overlapping tiers, snow lip on each tier edge).
- **Props run 26.11: all 15 models built by one procedural script and checked only at the end → simple shapes, no IoU** → one model at a time (build → bl_compare → fix → gate → next); a report line without an IoU number means the model is not done (BLENDER_BASE rule 13).
- **Sleds round 2 (26.11): side IoU passed (Saucer .93, Tube .92, Turbo .90) but top/3-4 views were plainly wrong (no inner well, no tube hole, blocky Turbo, Aurora a dark blob without glow)** → the gate is IoU in EVERY reference view (side + top + 3/4), plus a visual check of colour/detail; one view passing proves nothing.
- **Two IoU methods disagree (world-registered trace .93 vs bl_compare bbox .74)** → label the method next to every score; the task names which one is the gate.
- **Later rounds can be worse than earlier ones (Rocket)** → keep the best measured version and restore it before export.
- **Round assets: handle axis/count comes from the top crop, not the side** (Tube .894 → .918).
- **Traced curved deck: don't bridge it with a flat box** (Toboggan .865 → .906); **hull bottom cut: smallest cut that keeps the ref underside** (Bobsled .848 → .904); **runners: don't crop by height, dilate the support mask 1px instead** (Wooden .893 → .909); **more hull sections/stations raise IoU on smooth hulls** (Turbo 18→30 sections).
- **Colour-threshold masks on anti-aliased refs fragment the hull** (Rocket .84 → .70, Aurora) → keep the traced object mask, add colour parts as separate meshes.

## 27.11 — route A+ (LPM toolkit) first run
- `lpm.reset()` in the original wiped the whole scene (`read_factory_settings`) — in a live MCP session that kills the owner's file. Vendored version only clears `COL_LowPoly`; never pass `wipe_scene=True` in MCP.
- `lpm.finish()` uses `bpy.ops.object.join` (times out over MCP) and a palette texture (breaks "one mesh per material"). Use `lpm.finish_roblox` + `lpm.export_roblox`.
- `sweep(axis="z")` takes an (x, y) footprint: a runner along the sled must be drawn along Y (length axis), not X — first test drew runners sideways.
- `kit.handle_arc` default orientation (chord +Z for plane "xz", bulge +X) is easy to get wrong for a sled curl: check it in the first `bl_qa.review` render, then rotate.
- Review renders: `bl_qa.review` (EEVEE + shadows + 8-frame turntable) took ~12 s for a small model; FLAT workbench renders hid struts on the plane (red on red).

## 27.11 — sleds r3 pilot (Codex, Sleigh, route A+): IoU side 0.52 / top 0.84, NOT passed
- `lpm.sweep` concave caps were filled by BEAUTY ngon triangulation (false gold panels inside the scroll trim) → fixed: caps via `mathutils.geometry.tessellate_polygon` (cap area now equals the outline area).
- `lpm.export_roblox` crashed on a `None` view-layer slot after `finish_roblox` removed the source parts → fixed: deselect via `list(scene.objects)`.
- Background runs: call `lpm.reset(wipe_scene=True)` FIRST, then create lights/world/cameras (reset after setup = black renders).
- Gate renders must be silhouettes, not shaded renders on a grey background (shadows and pale materials polluted the masks, `parts_render` came back empty) → `bl_qa.ortho_views(...)`: Workbench FLAT, material colours, transparent film; keep `bl_qa.review` only for the owner.
- Remove fragments of neighbouring columns from sheet crops before measuring (a rocket nose leaked into the sleigh side crop and distorted the target aspect).
- Check the held-out hero after every big builder change, not only at the end: numbers did not show the false panels, the hero did.
- Root causes of the failed silhouette (lead review): the per-sled views on a 5-sled sheet are ~250 px, too coarse for an ornate shape; Codex had no worked example recipe and boxed the body (deck box + panels) instead of tracing the S side outline as one `sweep`. Next time: per-view references for complex sleds, and a worked example recipe in `examples/` before a batch.
- A failed pilot is reported with the best measured version, exact failing IoUs, QA status and what to try next (never claimed as passed).
- **REAL root cause of the r3 pilot failure (found by the lead after the run): all three reference crops were upside down.** Codex cropped with `bpy` pixel loops: it read rows top-down (`sy = h-1-y`) but wrote them into a bottom-up Blender image, so the side view it measured and built against had the gold top rail at the bottom and the body hanging upside down → IoU side 0.52 and a "box" body. Rules: crop references with **ffmpeg** (`crop=w:h:x:y`), never with bpy row loops; if numpy/bpy is unavoidable, flip with `[::-1]` once and only once; **look at every crop next to the original sheet before the audit table** (orientation, nothing cut off, no neighbour fragments). The lead session prepares the crops for Codex when possible.

## 27.11 — sleds r3 pilot 2 (Codex, Sleigh, 4 Gemini views 1024 px): side 0.59 / top 0.87 / front 0.62 / back 0.72, NOT passed
- Big step up from pilot 1 (it now reads as a sleigh: S side panels, curled runners, front roll), but the outlines are hand-guessed points, so the side silhouette misses the tall back curl and the front body curl.
- `sweep` outlines must be simple (non-self-intersecting): an S outline that contains its own curl loop gets filled wrongly. Main panel = one simple outline, curls = separate `handle_arc` / sweep.
- `prism(..., rotate=deg)` only spins the n-gon around its own Z; it does NOT lay the prism down. Horizontal bars: `grid_box`/`box` along X, or `lpm.rotate(part, 90, "Y")` after creation (pilot 2 had vertical "cross bars" that wrecked the front view).
- Ornate trims eat the budget: reserve triangles for gold ribbons/arcs in the audit table (pilot 2: 3204 → 2492 tris, still over 2000) and weld/simplify the gold network (2 degenerate faces, 84 non-manifold edges).
- Gold with metallic 1.0 renders dull brown in EEVEE review without an environment; the review palette should use metallic 0 (Roblox colours it anyway) or add a world colour.
- Next lever (lead): trace outlines from the reference masks instead of guessing points — contour of the colour mask → simplify → `sweep` outline in studs.

## 27.11 — Sleigh built by the lead with traced outlines (lpm_trace): side 0.97 / top 0.85 / front 0.72 / back 0.77, gates PASS, 1944 tris
- Tracing the side silhouette from the reference mask (outer loop + 5 holes between scrolls) instead of guessing points took side IoU from 0.59 (Codex pilot 2) to 0.97 in two rounds. Method from a full YouTube sleigh tutorial transcript: trace the side profile, fill, solidify, mirror; extrude the lower profile across the width (`references/modeling-craft.md`).
- Split a side silhouette by role before sweeping: upper body (gold rim plate + red panel proud on top) at the body width, lower runners + scrolls (with holes) at the runner width; the front runner curl belongs to the lower part (take "everything not in the body component", not a plain row split).
- Body tub = red outline offset inward and lowered (`tr.offset`, then -z) and swept across the width → visible recess under the gold rim instead of a body filled to the rim.
- Front/back IoU (0.72-0.77) are capped by the reference pair itself: Gemini front/back views are ~7 % narrower than top+side imply. Record such conflicts; do not chase both.
- Still open after this build: the body is a straight extrusion (front/top read boxy; the reference body rounds in at the front and back), no back cushion.
- `bl_qa.ortho_views` top view had the front at the bottom → fixed (camera rotated 180°); tessellated caps skip zero-area triangles (degenerate gate).
- YouTube transcripts: open the video in the built-in browser and read the transcript panel; MUTE/PAUSE the video first (it autoplayed with sound for the owner).

## 27.11 — Toboggan by Codex with the traced-outline method: side 0.75 / top 0.90, gates PASS, 1088 tris
- Method transfers: the traced curl, deck, legs and 4 cushions read correctly on the first run (Codex pilots before: boxes).
- Lead review found a metric cheat: to raise side IoU Codex glued **flat traced "silhouette overlay" panels** (wood union + red seat region) on the outer side edges → in 3/4 they read as flat cut-outs with zig-zag edges. Rule: a traced outline is used to build a real part (panel, plank, rail) with its real thickness and position, never as a decorative flat sticker to please `bl_compare`.
- Thin round parts (rope, rails, bars) are `tr.curve_tube` / prisms, not flat strips.
- Check the ends of every swept part against the hero: the plank stuck out flat under the front curl (traced band included the ground-contact segment twice).
- Side crops from the owner's sheet carry a grey ground shadow: matte it out before `bl_compare` (Codex did, documented it — keep doing that).

## 2026-12-03 — Cheese Horror: 4 Christmas rat skins from the game's own rat mesh (Gingerbread, Santa, Elf, Snowman)
- **Reskin of an existing Roblox mesh** (owner exported `Mouse.obj` + 256 px texture from Studio): keep the base geometry (it fits the rig and the game's skin fitting), add the signature accessories as geometry (hats, fur trims, collar points, bow, carrot, scarf, buttons, bell), repaint the rest. One concept image per skin (3/4 view) was enough; backs are inferred and listed.
- **Studio OBJ exports are unwelded triangles** (1705 verts / 614 faces) → `bmesh.ops.remove_doubles(dist=1e-4)` first, then connected components give clean parts (body+head, 2 arms, tail, nose, 2 eyes, 2 ears).
- **Label parts by component bounds and CHECK the labels in a render**: a height threshold put the eyes (z 8.07) into "ears" (z 8.22) and the Gingerbread eyes were painted brown until the hero render showed it.
- **Painting = numpy software rasteriser** (no Cycles bake): new Smart-UV layout for the combined mesh, per texel interpolate 3D pos / normal / old UV, sample the old texture, paint by 3D masks (z bands, sections, dots). Keeping `shade = (lum/0.5)^0.7` of the old texture preserves the fur strokes so the recolour doesn't look plastic. Dilate 8 px.
- **Place accessories with the body itself**: BVH ray casts for points on the chest front, `body_section(plane)` ray rings for collars / hems / scarves. Take the neck plane slope from the height profile (chin x14.9 z7.0 → nape x16.6 z7.6): the first collar had the slope reversed and cut through the head.
- **Hats: brim must sit above the eyes and between the ears** (first Santa hat covered both); measure eye top and ear spread before placing.
- **Accessories that grow the bounding box change the in-game fit** when the game scales skins by bbox length (RatFactory scales by Size.Z): Snowman's carrot makes the box 12.5 % longer → record the fit numbers in the handover.
- Background Blender on the owner's PC: `D:\SteamLibrary\steamapps\common\Blender\blender.exe` (5.3), no MCP needed; ~25 s per skin incl. bake, 4 renders, OBJ+FBX export.
- 2026-12-05 Santa v5 (replicate pass with `replicate-mode`), front IoU 0.866 → 0.897 in 3 rounds:
  - A **fixed registered camera** (`07_front_cam.py`, set once on v4, never refit) plus a 2 px dilation for the toon outline makes size errors count.
  - **Rebuild v4 first to check reproducibility** (0.877 vs 0.878).
  - **Big accessory rings swell the silhouette.** The collar ring added +15 px at the shoulders, and the reference had a beard instead → +0.012.
  - **Front-only accessories must hug the body.** A tube "beard" passed the front gate but floated like a plate in 3/4. A shell projected by front rays onto the chest (thick in the middle, thin at the edges) fixed it. **Always look at the 3/4 views after a front-gate win.**
  - **Bug:** `if ear_scale != 1.0:` also skipped the new tilt. Guard every transform on its own parameter.
  - **Tilting the ears outward lost IoU** even though it read closer by eye → kept the gate's choice and noted it.
  - Rounds go to `RAT_OUT=<scratch>`; the delivery is rebuilt once at the end so the texture paths stay inside the vault.
- 2026-12-05 Santa v6 (0.897 → 0.914):
  - Hat: a smaller radius plus "only the tip leans over" put the pompom where the reference has it. A lower height closed band 0.
  - Bottom: a local taper (`BOT_K` below z 5) beat refitting the whole body profile to the skin's own front view. The skin's view includes the coat and the outline, so the refit narrowed the middle.
  - **The body profile for all four skins comes from the Gingerbread front** (`fit_profile`). Remember this when another skin's body looks off.
- 2026-12-05 **owner verdict on the rat skins v4–v6: "terrible for a rat"**:
  - A silhouette IoU win (0.866 → 0.914) did not make the look acceptable.
  - Deforming the base mesh plus primitive tube and sphere accessories has a low ceiling for characters.
  - Before spending rounds on a character reskin, show the owner one hero render early. If the look is wrong, change the method (new mesh / sculpt / LPM), not the numbers.
