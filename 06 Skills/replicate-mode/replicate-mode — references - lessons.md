---
type: source
tags: [snapshot, replicate-mode]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/references/lessons.md"
---
> Снимок `rstudio-skills/replicate-mode/references/lessons.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

# Lessons (problem → what worked)

Add one line after every job (`claude-setup/LEARNING.md`).

## Carried over from upstream (4ghouls jobs)
- The core rows survive 2 px shifts and JPEG, so they can miss a missing 1-px side face or a 3-5 px corner nub
  (restroom sign job) → qualify lossless references with `--rows rows_rim.py`.
- Most of a job's time went into hand-nudged numbers (85 of 106 minutes) → one settings file + `fit.py`.
- A texture system that is wrong won't converge by adjusting (camo crown) → rebuild that part, don't keep nudging.
- A capture that changes by itself flips rows with no build change → fix seeds, timing and animation before round 1
  (`pass` captures twice on the first pass and warns).

## Ours
- 2026-12-05: python.org MSI fails in the Claude Code sandbox → NuGet build (`setup.md`).
- 2026-12-05 first real test (Ragdoll Sledding quests screenshot, 1174x655, JPEG source):
  - `estimate-capture` → `jpeg:96,soft=0.35`.
  - qualify took 33 s and gave 305 gate rows, catching 21/21 negatives.
  - The reference passes its own gate; a red patch over "Resets in" fails 18 rows and the tool names the regions to revert.
  - Gotcha: `study_tools start` auto-regions on dark UI came out as three huge "flat" boxes → name real regions by hand
    (title, tabs, each row, claim button, bonus bar) before qualifying.
- 2026-12-05 first Studio job: the TDS level bar (700x60) rebuilt as a static frame in Ragdoll Sledding. 4 passes took
  it from 42 to 16 failing rows out of 108.
  - qualify refuses images under 64 px → pad the reference with repeated edge rows outside the regions, and shift
    the UI by the same rows.
  - Upstream `worst_box` crashed (argmax of an empty window) on a 64 px tall image → fixed in `replicate_gate.py`.
  - Region boxes that touch background or rounded bar ends grade the sky against the game scene → keep boxes inside
    the element. Coarse `mass` rows still average the surroundings, so put a solid backdrop of the reference's
    background colour behind the element. That is a colour, not reference pixels.
  - A minimized Studio window captures as 160x28 → `capture_studio.ps1` now restores it for the shot and minimizes
    it again.
  - Viewport 1174x655 at 96 DPI maps 1:1 to capture pixels; offsets in px equal reference px.
  - `fit.py` can't drive Studio by itself, because only Claude's MCP talks to Studio. For Roblox, tune numbers by hand
    from the `adjust` advice. A bridge (a plugin reading a local JSON) would be needed for automatic fitting.
  - What still differed by eye: the font (the reference glyphs are wider than FredokaOne) and the exact divider
    positions → next time run `study_tools font` on a text box first.
  - Owner's eye on the result: "really good", but the font was Montserrat, not FredokaOne, and the text slightly
    smaller → E5 with Montserrat Heavy 16. `study_tools font` now also ranks Roblox's own fonts (Studio
    `content/fonts`) and takes `--light` for white text on dark (it used to rank the dark background). With that flag it
    puts Montserrat Black at the top of the Roblox faces. **Run it before the first build of any text.**
- `study_tools` line width prints `inf` for a region that is 100% ink (no background to measure from), harmless.
- 2026-12-05 first 3D job (Cheese Horror Santa rat vs a toon turnaround front, Matched-view without identity.py, silhouette only):
  - Register the camera once on the current model and freeze it in a script.
  - Dilate the render by the reference's outline width before IoU.
  - A front-only gate can be passed by geometry that is wrong in 3/4 → add a 3/4 eye check (or a second registered view) before keeping a round.
  - Three causes in three rounds was enough for a reskin. Stop and list the rest with band numbers.
- 2026-12-05 Santa v6:
  - When two variants tie on the gate (H4 = H5 = 0.909), let the eye check pick and log why.
  - When the gate prefers a variant that breaks a signature detail (H3: pompom in the wrong place), drop it and log the reason.
