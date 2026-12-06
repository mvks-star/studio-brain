---
type: source
tags: [snapshot, replicate-mode]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/SOURCE.md"
---
> Снимок `rstudio-skills/replicate-mode/SOURCE.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

# Source

Based on **Replicate Mode by 4ghouls** (Discord, zip `replicate-mode-4ghouls.zip`, received 2026-12-04).
The zip carries no license file. The owner decided to adopt and modify it for private use in this repo.
Security review: studio-brain `05 Sources/Replicate Mode (4ghouls) — security check.md`.

## Kept (code reviewed line by line, unchanged except the replicate_gate.py docstring)
- `replicate_gate.py`, `teacher_grade.py`, `fit.py`, `study_tools.py`, `identity.py`, `motion.py`, `rows_rim.py`
- `capture_studio.ps1` (from upstream `4-act-game-dev`)

## Dropped
- `data/`: the author's archive of earlier packages, example targets and videos (47 MB, never run by the skill).
- C++ backend (`cpp/`): a faster, bit-identical copy of the Python. The tools fall back to Python when it is absent.
- Manga rows, the benchmarks (`manga/`, `manga_hd/`, `rim_bench/`, `bench_all.py`) and the `library/` examples.
- Upstream tests, `verify_data.py`, `check_docs.py`, `ring_audit.py`, `flawgen.py`, the `.pyc` caches.
- The 4-act-mode and 4-act-game-dev skills, and the Worker and Teacher agent definitions.

## Changed
- Roles: one builder plus code checks plus one final eye check, instead of a Ring Leader with Worker and Teacher agents
  every round.
- Reports stay honest and complete. The upstream rule was "the user sees only `cycle done`".
- Wired to our skills: roblox-ui-designer, blender-image-to-3d, roblox-animation, roblox-vfx, video-breakdown.
- Own `selftest.py`.
