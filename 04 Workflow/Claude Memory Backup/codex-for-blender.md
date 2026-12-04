---
name: codex-for-blender
description: "Blender modelling goes to the owner's Codex CLI (headless Blender), not to Claude Sonnet/Haiku subagents"
metadata:
  node_type: memory
  type: feedback
  originSessionId: a3006957-e08b-462f-88fa-3112d13fe6a5
  modified: 2026-11-26T19:25:32.539Z
---

For Blender modelling, delegate to Codex CLI, not to Sonnet/Haiku subagents. Codex: `C:\Users\maksg\AppData\Local\OpenAI\Codex\bin\<hash>\codex.exe exec --skip-git-repo-check -s workspace-write -C <folder> -c model_reasoning_effort="high" "Read <TASK>.md ..."`, run in background, log to a file. Codex has no Blender MCP, so it runs Blender headless: `D:\SteamLibrary\steamapps\common\Blender\blender.exe --background file.blend --python script.py`. Brief = a task .md in the work folder (refs, rules, export settings, report file) **and it must name the pipeline: skill `blender-image-to-3d` (gates IoU 0.85/0.90, per-part numbers via `scripts/bl_compare.py`, game-ready = one mesh per material + moving parts separate), its `references/roblox-lessons.md`, and vault `04 Workflow/Low-poly Model Pipeline.md` (windmill: numbers measured with ffmpeg, rounds with FEEDBACK<N>.md, owner close-up review).** The 26.11 run-1 briefs missed this, so Codex worked without the skill. Codex exec can't be messaged mid-run: corrections go into the next round's FEEDBACK file.

**Why:** owner 26.11: "Codex works with Blender better"; the Sonnet agent's sleds were weak. It also saves Claude usage.

**How to apply:** any 3D/Blender job → write task md → launch Codex in background → check its REPORT.md and compare images. Related: [[references-before-models]].

**Launcher (mandatory):** never brief Codex by hand — use `rstudio-skills/claude-setup/codex/run-codex-blender.ps1 -WorkDir -TaskFile -Job`; it prepends `BLENDER_BASE.md` (skill + lessons + windmill pipeline + gates). Owner 26.11: "I can't remember all details" — the system must not rely on memory.
