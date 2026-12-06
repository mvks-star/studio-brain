---
type: source
tags: [snapshot, roblox-image-gen]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-image-gen/SKILL.md"
---
> Снимок `rstudio-skills/roblox-image-gen/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-image-gen]] · Репозиторий: [[rstudio-skills]]

---
name: roblox-image-gen
description: Generate reference and concept images for Roblox work with Google Gemini image models (Nano Banana Pro first) - GUI screens and theme boards, icons, VFX textures, flipbooks and effect key frames, animation key-pose sheets, builds and props (orthographic views), skies, game thumbnails. Claude writes the prompt itself. Routes in order - Google AI Studio API key (switch models by quota), the user's Gemini account in a browser, ChatGPT as the last resort. Use whenever a task needs a picture that doesn't exist yet (a reference, concept, mood board, texture or icon), or the user asks to generate, draw or concept an asset. Pairs with roblox-ui-designer, roblox-vfx, roblox-map-builder, roblox-build-fx and roblox-cutscenes, which turn the image into the real thing.
---

# Roblox Image Gen (references, concepts, textures)

> **Shared rules (every skill).**
> 1. Priority: the owner's reference → the owner's words → the game's theme → kit defaults. A reference
>    beats everything (colours, strokes, shadows, font, corners, spacing); taste and kit defaults never
>    replace what the reference shows.
> 2. Text: a label gets either a shadow or a UIStroke, never both. Surfaces (buttons, cards, windows) may add a UIShadow for depth.
> 3. No uploads to Roblox (`claude-setup/NO-UPLOADS.md`): prepare files, the owner uploads. Never use usage credits.
> 4. Never write API keys or tokens to files or chat.
> 5. Studio MCP tools and Open Cloud scopes: `claude-setup/tools.md`.
> 6. Shared asset ids (`claude-setup/ASSETS.md`): every icon = placeholder `rbxassetid://121789793513013` until the final-polish pass;
>    text outline = plain UIStroke by default, text shadow only when asked.
> 7. Before finishing, check the "Частые ошибки (никогда)" section at the end of this file.

Generated images are **inputs**: references to build from, or flat textures and icons the **owner** uploads
by hand after checking them. Claude never uploads them (`claude-setup/NO-UPLOADS.md`: ban risk on the owner's account).
The real screen, effect or build is still made with the matching skill. Claude writes every prompt;
the user never has to.

## Routes (try in this order)

### 1. API: Google AI Studio key (best for files and batches)
- **The key never goes into chat, the repo or a committed file.** In a cloud session ask for it with
  `request_credential` as a network secret for host `generativelanguage.googleapis.com`, header
  `x-goog-api-key`. On the user's PC it lives in the user environment variable `GEMINI_API_KEY`.
- **Models:** don't hardcode IDs, they change. List them with
  `GET https://generativelanguage.googleapis.com/v1beta/models` and pick image-output models:
  Nano Banana **Pro** for finals and anything with text, the faster Nano Banana for drafts and variations.
- **Switching by limits:** on HTTP 429 / `RESOURCE_EXHAUSTED` wait the `Retry-After` once, then step
  down to the next model. If every model's daily quota is gone, go to route 2 or tell the user.
- **Script:** not written yet because it needs a key to test. First API session: write `kit/gen_image.py`
  (Python standard library only: `urllib`, `json`, `base64`; arguments: prompt file, model, aspect, count, out dir),
  test it on one image, then commit it here.

### 2. Browser: the user's Gemini account (Nano Banana Pro in gemini.google.com)
- When there is no key or the API quota is gone.
- Needs a browser tool in the session: the built-in browser pane of the Claude desktop app, or Claude in
  Chrome. A plain cloud session has neither. Load that browser's skill first.
- The user signs in once (sign-ins persist in the built-in pane). Claude types the prompt, waits and looks
  at the result. In the first session check whether a generated image can be saved to disk from there; if
  not, the user saves it to the path Claude names.
- The Gemini app has its own daily image quota per account. When it's out, say so and stop.

### 3. ChatGPT image generation (last resort)
Same prompt, same output rules.

## Writing the prompt

Build it from these parts, in this order, one short clause each:

```
Subject      what exactly, one object or one screen
Use          "Roblox game <icon | UI theme board | VFX texture | ...>", so the model picks the right framing
Style        the target style in words (see the list below) + 1-2 references by description, never by brand
Composition  view (front / 3/4 / top / orthographic), framing, aspect ratio
Background   solid colour for easy removal (#00FF00 or flat white), or black for additive VFX
Palette      3-5 colours (hex when the game has a theme)
Avoid        text, watermark, logos, extra objects, perspective distortion, cropped edges
```

Style words by target: Studs theme = "chunky glossy plastic buttons, thick black outline, bright
saturated gradients, stud texture"; Bright = "glossy navy panels, tinted outlines, rounded corners";
low-poly = "flat-shaded low-poly, few large faces"; voxel = "voxel art, small cubes"; stud/LEGO-like =
"toy brick style with round studs"; PSX = "PS1 low-res textures, vertex jitter look".

## Icon style = Gvesster (owner rule, 6.12)

Every generated icon (GPT, Gemini, any route) must look like the **Gvesster Studs Icon Pack** and the
owner's other icon references, so that nobody can tell whether Gvesster or the AI made it. No own style:
no other outline, no realism, no glossy photo gradients, no other perspective.

**Style passport** (measured on the v6 sheet, vault note `Gvesster — иконки для генерации`):
1. Silhouette: simple, chunky, toy proportions; front or slight 3/4; the object tilted a little.
2. Two variants of each icon: (a) thick dark navy outline `#0d0f32`/`#03042e`, about 7-9 % of the icon width,
   even, rounded joins; (b) the same icon without the outline. The free pack also has white-outline and flat white (for ImageColor3).
3. Fill: flat cel shading in 3 tones (base, lighter top-left, darker bottom-right). No noise, no photo
   gradients. Round or glossy objects get one white oval highlight top-left.
4. Studs: raised rounded squares on big surfaces (lighter than the base, soft shadow), 3-5 per face,
   following the shape. This is the signature detail.
5. Shadow: soft grey semi-transparent drop shadow down-right (about 5 % of the size), no outline.
6. Faces: yellow "noob" skin, round dark eyes with a white dot, blush, small smile.
7. Palette: red `#d73850`/`#e0727c`, yellow `#e8c465`, green `#59b659`, blue `#61a6c3`, cream `#e7dba2`,
   cold white `#e8f1f1` (snow and fur = white with a blue shadow).
8. No text, centred, transparent background, one size across the set.

**How:** attach 2-3 Gvesster icons of the same kind (`roblox-ui-designer/assets/icons/GvessterFreePack/`)
as reference images with the prompt, and put the passport words in the Style clause.
**Check "can't tell":** place the result next to those 2-3 icons. If the outline, fill, studs or shadow
differ, redo it: never accept "close enough".

## Recipes

| Need | Ask for | Then |
|---|---|---|
| **GUI theme** | A **theme board**, not a full screen: panel, header, 3 button states, tab, pill, progress bar, close button, palette strip, 16:9, front view | Take colours, edges and shapes into UIKit tokens (`roblox-ui-designer`). Text inside generated UI is often wrong: build real text in Studio. Layout still comes from the skill's UX rules |
| **GUI screen mock** | One screen, flat front view, no device frame, big readable labels | Use as a layout/look reference only, then mock in Figma or build with UIKit |
| **Icon** | One object, centred, 1:1, 3/4 view, **Gvesster style passport (section above) + 2-3 Gvesster icons attached**, solid #00FF00 background, no text. For a set keep the same prompt and change only the object | Remove the background, trim, export 256 px, add the 3 variants (dark outline, white outline, white for tinting) like the Gvesster pack, hand the files to the owner to upload (`roblox-ui-designer/assets/icons/README.md`) |
| **VFX texture** | White/greyscale shape on pure black, centred, soft edges, no perspective, 1:1 | Check the edges fade to black, then use it in a ParticleEmitter/Beam (`roblox-vfx`) |
| **VFX flipbook** | "4x4 grid of frames, same size, evenly spaced, <effect> from start to end", black background | Check that frames line up on the grid, then set the emitter's flipbook layout |
| **Effect or event concept** | 3 key frames (start, peak, end), 16:9 | Turn into emitters, beams, lighting and sky with `roblox-vfx`; time it with `roblox-cutscenes` |
| **Sky** | A wide panorama or separate sky layers (clouds, glow, rays) | A full 6-face skybox rarely matches at the seams: prefer layers on large planes or a sphere |
| **Animation** | Key-pose sheet: same character, side view, 4-6 poses left to right, neutral background | Poses and timing go into the Animation Editor; the image is not the animation |
| **Build / prop** | Orthographic front + side + top and one 3/4 view on neutral grey, with a 5-stud Roblox character for scale | Block out with the right sizes first, then detail (`roblox-map-builder`, Blender) |
| **Game icon / thumbnail** | 1:1 icon or 16:9 thumbnail, one clear focal point, readable at small size | The user approves; no text from the model, add title text yourself |

## Iterating
- Ask for 2-4 variations per prompt, then change **one** thing at a time.
- After 2 rounds that still miss, change the route or the source (asset store, Blender, a commissioned
  artist), not the wording a tenth time.
- No names, characters or logos from other games or brands in prompts or results.

## Saving
- Files go to `<repo>/<skill or game>/refs/gen/<YYYY-MM-DD>-<slug>.png`.
- Every image gets a line in `refs/gen/gen-log.md`: date, route, model, prompt, chosen variant, where it was used.
- Commercial use of generated images: the user checks the current Google (or OpenAI) terms; Claude can only point to them.

## Частые ошибки (никогда)

Rules from the owner's reviews, format "wrong → right". Add one line per correction.

- Icon in the model's own style (realistic, glossy, thin outline) → Gvesster style passport + 2-3 Gvesster icons attached; redo until it can't be told apart (owner, 6.12).
