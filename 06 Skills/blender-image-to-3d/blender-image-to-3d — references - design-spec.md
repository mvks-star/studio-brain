---
type: source
tags: [snapshot, blender-image-to-3d]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/blender-image-to-3d/references/design-spec.md"
---
> Снимок `rstudio-skills/blender-image-to-3d/references/design-spec.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[blender-image-to-3d]] · Репозиторий: [[rstudio-skills]]

# Design spec (before Phase 2)

Status: **untested** — from TikTok videos; verify on the first real model before treating it as a rule.

Source: TikTok @oddblockstudios "Design Spec Method" / "Silhouette Method" (studio-brain
`04 Workflow/Design Spec Method.md`), owner rules 2026-11-23.

## Flow
1. References: hero, turnaround, exploded diagram (see SKILL.md Hybrid mode for when to split views).
2. Gemini writes the spec with the prompt below (Claude's vision is weaker; Codex is text-only).
3. Claude builds from the spec + images in Blender (parameter file, numbers from the spec).
4. Silhouette gates (`bl_compare.py`): crop where outlines disagree, fix those parts, repeat until the score
   stops improving; report the score each round.

## Spec prompt (for Gemini)
```
Here are reference images of ONE [thing] for my [game] (hero, turnaround, exploded diagram).
Write a build spec a 3D modeller can follow, in markdown:
1. Overview: one paragraph
2. Proportions: length : height : width, and each part as a % of the total length
3. Parts list: back to front, with shape, size, how it attaches and exact counts
4. Colours: a hex code for every material and every glow
5. Glow parts: what lights up and how bright
6. Moving parts: what pivots, slides or animates
7. Conflicts: where the images disagree, trust the hero
Plain, precise, no fluff.
```
Add for our pipeline: "8. Detail: which small repeated details are painted (texture/colour bands) instead of
modelled." 

## Rules
- Where the spec has no number, the agent guesses — guesses are where models break. Ask Gemini again rather
  than invent a number.
- **Moving parts** from section 6 become separate objects with the origin on the pivot/rotation axis and a clear
  name (`Trigger`, `Magazine`), so FBX export and Studio animation work without re-rigging.
- Small repeated detail is painted, not modelled (corn kernels = rows painted on a tapered cylinder).

## Example (GOBBLE RAIL, from the video)
- Proportions: length : height : width = 10.0 : 4.8 : 2.6; feather fan stock 0–22 %; roast turkey receiver
  14–44 %; corn rails 42–82 %; wishbone muzzle 80–93 %.
- Exact counts: tail feathers exactly 13; ribs on the cranberry can 8; kernel rows per cob 10–12; pie coil rings 2.
- Colours: roast skin #C86218; feather tips #FFD54F (emissive); cranberry gel #A00D2D; corn kernels #ECC22B;
  pie filling #E0711E; brass trim #C9A84C.
- Moving parts: trigger rotates back ~15° on fire; magazine drops along a 15° axis; wattle swings like a pendulum.
