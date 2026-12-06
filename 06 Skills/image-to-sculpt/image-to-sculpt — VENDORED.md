---
type: source
tags: [snapshot, image-to-sculpt]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/image-to-sculpt/VENDORED.md"
---
> Снимок `rstudio-skills/image-to-sculpt/VENDORED.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[image-to-sculpt]] · Репозиторий: [[rstudio-skills]]

# Vendored: image-to-sculpt

- Source: https://github.com/gokayfem/image-to-sculpt (commit 454381c13f2506b12d392e9286a8d32fc9549566), MIT licence (see LICENSE).
- Copied: skills/image-to-sculpt only (SKILL.md, references, scripts, templates). Gallery, tests and adapters left out.
- Audit (2026-11-09): read SKILL.md and references; no hidden instructions. Python only calls Blender and ffmpeg via subprocess; network goes only to fal.ai through fal-client (paid, needs FAL_KEY), downloads limited to https. No eval/exec, no secrets read except FAL_KEY (never printed).
- Use here: offline mode only (no FAL_KEY): a front cut-out with alpha + views imported from Ember's sheets (`views --import`). Deps: `pip install scipy scikit-image matplotlib`. Blender is not installed in the cloud, so `blender`/`film` stages are skipped; `finish` writes OBJ/STL.
- Test case was `character/ember/sculpt_test/` in `mvks-star/video-skills` (removed 2026-11-14 with Ember; still in that repo's git history).
- Moved here from `mvks-star/video-skills/.claude/skills/` on 2026-11-14 (Blender skills live in this repo). **Never set FAL_KEY:** fal.ai is paid, and paid usage is off-limits for this account.
