---
type: source
tags: [snapshot, rstudio-skills]
status: snapshot
updated: 2026-11-20
source: "rstudio-skills/AUDIT.md"
---
> Снимок `rstudio-skills/AUDIT.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[rstudio-skills]] · Репозиторий: [[rstudio-skills]]

# Skills audit (2026-11-16)

Owner's priorities: reference first, every review becomes a rule. Severity: 🔴 breaks results, 🟡 slows or confuses, 🟢 polish.

## Across all skills
| Problem | Fix |
|---|---|
| 🔴 No test tasks and no reviewer rubric (only blender-image-to-3d has `evals/`) | In each skill: 3 test tasks + a rubric for the reviewer agent + "Частые ошибки" |
| 🟡 Studio scripts are installed in different ways (`multi_edit` vs `ScriptEditorService:UpdateSourceAsync`), and "require a clone" is repeated everywhere | One "Install a kit into Studio" section in `claude-setup/`, each skill links to it |
| 🟡 Screenshot method differs per skill (Figma, PowerShell `CopyFromScreen`, `screen_capture`) | One verify recipe: `screen_capture` + PowerShell fallback + numeric checks |
| 🟢 `tools.md` sits in ui-designer but every Roblox skill needs it | Move it to `claude-setup/tools.md` |

## Per skill
| Skill | What gets in the way | Fix | Stage |
|---|---|---|---|
| **roblox-ui-designer** | 🔴 The `description` and step 4 still sell themes "Studs"/"Bright", and the lessons "Always the game's own theme" and "References = layout only" contradict the new rule #1. 🔴 60 lines of lessons mix taste (studs only on big surfaces, header hues) with technique (TextScaled, CanvasGroup clipping). 🟡 "Mock in Figma first… you cannot see Studio" is outdated: `screen_capture` works locally. 🟡 No theme file format exists for measured references. 🟢 Badges ("OP!") marked "not solved" | Stage 2 plan: one theme from references (`theme-<name>.md`), techniques only in rules, taste → `house-style.md` ("only without a reference"), new description, a shadow helper in the kit, Pillow measuring script | 2 |
| **roblox-ui-motion** | 🟡 No text-per-character engine (counters with separators, timers, wave, shake). 🟡 Presets are spread between SKILL.md and motion-guide.md, no catalogue showing what each looks like. 🟢 No "what not to animate" list | `Text` module, `MOTION.md` preset catalogue with timings, shared hover/press defaults taken from the reference | 3 |
| **roblox-build-fx** | 🔴 Flash, Spiral, Slide need rework (owner); no Voxel / Vortex. 🟡 Verification is numeric only (final positions); nothing checks how the motion looks (no frame captures). 🟡 Short SKILL.md: no guidance on which style suits which moment | Redo the 3 styles, add 2, "style → moment" table, capture 3 frames mid-build during playtest | 5 |
| **roblox-map-builder** | 🟡 Large catalogue (561 shapes, 18 sheets) but no guidance on style (voxel / stud / old textures); owner wants separate style skills. 🟢 Long rule lines (>200 chars) are hard to scan | Clean up, split styles into their own skills, shorten rules | 5 |
| **roblox-vfx** | 🟡 No environment section (Sky from a panorama, Lighting, Atmosphere, post-effects). 🟢 Previewing bursts needs a manual Rate hack | Add "sky and environment" by references; a `VFX.preview(name)` helper | 6 |
| **roblox-cutscenes** | 🟡 One example scene only; "Verify (you can't watch it)": nothing captures frames from a playtest. 🟢 Subtitle style is hard-coded (Gotham Heavy) instead of taken from the game's UI theme | 2–3 more recipe scenes, frame captures during playtest, subtitles use the UI theme | later |
| **roblox-game-growth** | 🔴 Refers to tool `run_script_in_play_mode`, which no longer exists (now `start_stop_play` + `get_console_output`). 🟡 Doesn't know Open Cloud reads (game passes, products, places) are available without a key | Fix the tool names, link `tools.md` Open Cloud table | quick fix |
| **roblox-image-gen** | 🟡 `kit/gen_image.py` "not written yet". 🟡 Python is not installed on this PC (only the Store stub) | Install Python, write and test the script | when needed |
| **blender-image-to-3d** | 🟢 Solid (phases, gates, evals). 🟡 No Roblox export (FBX → owner uploads → `insert_asset`) and no Roblox budgets | Add a "Roblox delivery" section | 7 |
| **image-to-sculpt** | 🟡 Heavy vendored pipeline (CLI + Python), needs Python, which is missing. 🟢 No evals | Decide at stage 7: keep, or merge into the owner's model skill | 7 |
| **lowpoly-style** | 🟢 Third-party art direction (PS1/Lethal Company), no Roblox budgets | Fold into the owner's model skill at stage 7 | 7 |

## Order
1. ~~Quick fixes~~ done: game-growth/cutscenes tool names, `tools.md` moved to `claude-setup/`.
2. Stage 2 (UI): wait for the owner's references.
3. Then motion → build-fx/map → VFX → Blender, each ending with test tasks + rubric.
