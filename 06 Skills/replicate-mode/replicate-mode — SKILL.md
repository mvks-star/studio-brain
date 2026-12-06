---
type: source
tags: [snapshot, replicate-mode]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/SKILL.md"
---
> Снимок `rstudio-skills/replicate-mode/SKILL.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

---
name: replicate-mode
description: Our copy mode for Roblox and Blender - match a reference exactly (UI frame, HUD, scene, 3D model, animation timing, VFX) with a frozen measuring gate instead of eyeballing - tolerances computed from the reference before building, keep-best with revert, a forced method change after 3 stuck checks, number tuning by fit.py with no model calls, identity checks for 3D, a motion-timing gate for video, and a mechanical teacher script that also catches pasted reference pixels. One builder plus code checks plus one final eye check, so it is cheap. Use whenever the owner says "replicate", "copy this 1:1", "make it exactly like the reference", "match this screenshot/video/model", or when a UI, model or animation must match a reference and roblox-ui-designer, blender-image-to-3d or roblox-animation need a pass/fail verdict.
---

# Replicate Mode (ours, v1)

> **Shared rules (every skill).**
> 1. Priority: the owner's reference → the owner's words → the game's theme → kit defaults.
> 2. No uploads to Roblox (`claude-setup/NO-UPLOADS.md`). Never use usage credits.
> 3. Never write API keys or tokens to files or chat.
> 4. Save every reference the owner sends into the vault first (studio-brain `00 Inbox/files/`), then work.

Based on Replicate Mode by 4ghouls, cut down and rewired for our pipeline (what we kept and changed: `SOURCE.md`).
This skill only **measures and decides**. How to build comes from the role skill: `roblox-ui-designer`,
`blender-image-to-3d`, `roblox-animation`, `roblox-vfx`, `video-breakdown`.

## The idea in one paragraph
Before building, `replicate_gate.py qualify` looks only at the reference and computes, for ~100 measurements per
region (light levels, palette, shapes, edges, detail, small marks), how far an honest copy may drift. It does that by
making "harmless" variants of the reference (2 px shifts, light blur, JPEG, resampling) and "broken" variants (missing
element, wrong colour, blur, extra blob...). A measurement becomes a gate row only if every harmless variant passes it
and a matching broken one fails it. The result is saved and hashed ("frozen"): editing a tolerance or the reference
afterwards makes every check UNMEASURED. So nobody, Claude included, can loosen the bar once building starts.

## Needs
- Python 3.12 + numpy, Pillow, opencv-python. Owner's PC: `%LOCALAPPDATA%\Programs\Python312\python.exe` (not on
  PATH; call it by full path, below `$py`). New PC: install as in `references/setup.md` (hash and signature checks).
- ffmpeg/ffprobe on PATH (video references, h264 capture model).
- Roblox Studio (MCP) for Roblox captures, Blender (MCP) for model renders.

```powershell
$py = "$env:LOCALAPPDATA\Programs\Python312\python.exe"
$rm = "$env:USERPROFILE\.claude\skills\replicate-mode\scripts"
```

## Roles: one builder, code teacher, one eye check
Upstream runs a Ring Leader, a Worker and a separate Teacher agent every round (up to 8 rounds). We don't.
1. **Builder** = this session (or one Codex run for Blender, via `run-codex-blender.ps1`). It studies, freezes the
   gate, builds, and runs every check itself.
2. **Teacher** = `teacher_grade.py`, every round. It re-freezes the gate in its own folder, captures on its own,
   compares digests, audits the keep/method history, scans the build for pasted reference pixels.
3. **Eyes, once**, when the gate passes: one fresh cheap agent (Sonnet, `general-purpose`) or Gemini looks at the
   rating board and answers the 10 zooms. Then the owner looks. Never a self-score as approval.
4. **Reports stay.** Unlike upstream ("say only cycle done") we report honestly: what passes, what is X, what was not
   verified.

## Lanes
- **Registered:** the work can be captured at the reference's exact size and framing - a UI frame, HUD, menu,
  fixed-camera scene. Every gate row decides.
- **Matched-view:** the camera can't match - a 3D model from turnaround images, a pose. 5-15 identity checks
  (`identity.py`) decide, plus our silhouette tools (`blender-image-to-3d`: `bl_compare`, `bl_qa`).
- **Motion:** timing of a clip (animation, VFX, UI motion) - `motion.py compare`.
A state that can be Registered is never graded as Matched-view to make it easier.

## Steps
### 1. References
- What the owner gave first; then find more if a view is missing (never guess a missing state, mark it X).
- Cleanest source: lossless PNG > JPEG > video frame. Video: `video-breakdown` first, stills halfway between changes,
  plus a neighbouring frame of each still as `refs/<state>_heldout.png`.
- `refs/sources.md`: file, source, size, sha256, lossless yes/no, what it shows. All of it in the vault
  (`03 References/files/<game>/replicate/<job>/`).
- Registered UI from a screenshot of a different size: crop and scale the **reference** once to the Studio viewport size
  before qualifying, and log it in sources.md. Never resize a capture to fit.

### 2. Study (before any build)
```powershell
& $py -X utf8 -I "$rm\study_tools.py" start --ref refs\STATE.png
```
One call: capture setting, proposed `regions.json`, measured palette / line widths / text heights, row-file advice,
draft `identity.json`. Rename regions after real parts ("title", "claim_btn", "bar"), so a failing row names the part.
`font` ranks installed fonts against a text box; `trace` gives shapes as polygons (geometry only).
Write `study.md`: what it is, lane per state, element list back to front, the 3-7 things that make it *this* look.

### 3. Freeze the gate
```powershell
& $py -X utf8 -I "$rm\replicate_gate.py" estimate-capture --image refs\STATE_source.png
& $py -X utf8 -I "$rm\replicate_gate.py" qualify --ref refs\STATE.png --heldout refs\STATE_heldout.png --regions regions.json --capture MODEL --out gate\STATE
```
- `--capture` = how the reference was made (`none` for a lossless screenshot; `jpeg:Q`/`h264:QP` for compressed). The
  candidate goes through the same damage before comparing, so a perfect copy doesn't fail on JPEG noise.
- Lossless reference: add `--rows "$rm\rows_rim.py"` (1-px edges and bevel faces; Studs theme black bevels need it).
- Identity checks: `identity.py freeze --spec identity.json --out identity_lock.json` before the first build.
- ~3 min on 1080p: run in the background, build the first slice meanwhile, no check until frozen.
- Never edit a tolerance, never re-qualify to get a better result. Edited `regions.json` = re-qualify and log why.
- Report `blind_spots` from the output: flaws this gate can't see on this reference; cover them with identity checks.

### 4. Build, one change per part per pass
- First slice in the real medium (real StarterGui frame, real Blender mesh), captured with code at the reference size:
  - **Roblox:** read the viewport with `execute_luau` (`workspace.CurrentCamera.ViewportSize`), then
    `powershell -NoProfile -File "$rm\capture_studio.ps1" -Out cap\E1.png -Viewport WxH` (`-Aspect A` fits the
    reference aspect). Studio must be visible; UI frames are static in StarterGui (see `roblox-ui-designer`).
  - **Blender:** render from the solved reference camera at the reference resolution (`bl_qa.ortho_views` or a camera
    render), transparent background off unless the reference has one.
- Each pass:
```powershell
& $py -X utf8 -I "$rm\replicate_gate.py" check --gate gate\STATE --cand cap\E2.png --label E2 --base out\E1.json --out out --note "what changed"
```
  It prints failing rows by region (`fix first`), advice (`adjust`), and **KEEP / NOT KEPT**. NOT KEPT = revert before
  anything else; rows that passed must keep passing. Multi-state jobs: `pass --job job.json` captures and checks every
  state in one call and snapshots the build files; `revert --job job.json --to E1` restores them.
- **Numbers go to fit.py, not to passes.** Keep sizes, offsets, colours, spacing, stroke widths in one settings file
  the build reads (a JSON the Luau builder or bpy script reads). Once structure is right:
  `& $py -X utf8 -I "$rm\fit.py" PARAMS.json --out fitout` - it renders, measures and searches with zero model calls.
  For Roblox the render command is the builder + capture; for Blender a `render.py` with `fit_render(values, out_dir)`.
- **Three fails in a row on one row = method change.** After the 2nd the tool prints `METHOD CHANGE DUE NEXT CHECK`;
  name it on the 3rd with `--method-change "..." --method-rows row,row`. Then look up `references/lessons.md`.
- Resume after a stop: `replicate_gate.py status --job job.json`.

### 5. Hand-off and grade
- Own check shows `GATE PASS` in every state, every identity check passes, motion `MOTION PASS` where motion matters.
- Write `teacher_job.json` (schema at the top of `teacher_grade.py`; capture is an argument list, no shell) and run:
```powershell
& $py -X utf8 -I "$rm\teacher_grade.py" --job teacher_job.json --out teacher
```
  Fix every FAIL and LOOK. It never exits 0: exit 4 means "nothing mechanical left, eyes needed".
- Rating board: `replicate_gate.py rating --gate gate\STATE --cand cap\FINAL.png --label FINAL --out board.png`.
  One fresh agent or Gemini answers zooms 1-10; any visible difference is blocking even if every row passes.
- Report to the owner: gate digests, rows passing, blind spots, X items, the board image (SendUserFile), what is not
  verified. Files and boards into the vault, push.

## Where it plugs in
| Skill | Use |
|---|---|
| `roblox-ui-designer` | Registered lane for "frame 1:1 from a reference" (e.g. the CTA quest frame): gate + fit.py for sizes/colours |
| `blender-image-to-3d` | Matched-view: identity checks next to bl_compare IoU; keep/revert; method-change rule; fit.py for lpm_trace params |
| `roblox-animation` | `motion.py compare` on reference clip vs our render (same camera, same fps) next to the 3-sheet pose compare |
| `roblox-vfx`, `video-breakdown` | motion gate + rating board for effects copied from video |

## Never
- Paste the reference's own pixels, art, logos or font files into the build (the teacher scan catches it). Rebuild.
- Resize, crop or warp a capture to score better; capture at the reference size.
- Loosen the bar: edit tolerances, re-qualify for a better result, or call UNMEASURED a pass.
- Upload anything to Roblox.

## Files
- `scripts/replicate_gate.py` qualify / check / pass / rating / revert / status / timing / estimate-capture / digest
- `scripts/teacher_grade.py` the mechanical teacher, `scripts/fit.py` number tuning, `scripts/study_tools.py` study
- `scripts/identity.py` frozen identity checks, `scripts/motion.py` motion timing gate, `scripts/rows_rim.py` 1-px rows
- `scripts/capture_studio.ps1` Studio capture even under other windows, `scripts/selftest.py` check this PC
- `references/setup.md` install with checks, `references/lessons.md` problem → what worked (add after every job)
