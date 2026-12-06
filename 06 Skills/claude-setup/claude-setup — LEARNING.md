---
type: source
tags: [snapshot, claude-setup]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/claude-setup/LEARNING.md"
---
> Снимок `rstudio-skills/claude-setup/LEARNING.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[claude-setup]] · Репозиторий: [[rstudio-skills]]

# Every agent run teaches the skill (owner rule 2026-11-26)

Applies to every session and every agent (Claude subagents, Codex, cloud sessions) on any skill.
Goal: the next agent does the same job faster and better, without repeating our mistakes.

## Before the job
- Read the skill's `SKILL.md` **and its lessons file** (`references/*lessons*.md` or the "Частые ошибки" section).
- A brief to a subagent / Codex must name the skill, its scripts (e.g. `blender-image-to-3d/scripts/bl_compare.py`)
  and the lessons file, and tell the agent to read them first. Never send an agent in "cold".

## During the job
- Keep a running `LESSONS.md` (or a `## Lessons` section in the report) in the work folder: one line per thing
  that cost time or failed, and the fix. Format: `problem → what worked`. Write it as you go, not at the end
  (runs get cut off by limits).

## Right after the job (the lead session does this, same turn)
1. Read the agent's lessons + report + the owner's feedback on the result.
2. Fold each **new, general** lesson into the skill: a line in the lessons file, or a "wrong → right" line in
   "Частые ошибки (никогда)", or a fix in a script. One line each; drop duplicates and one-off details.
3. Owner corrections always become a rule (they beat agent lessons).
4. Commit + push the skill repo, and reinstall the skill copy in `~/.claude/skills` so the next session uses it.
5. Mention in the vault game note which lessons were added.

Untested ideas from videos/posts stay marked "untested" until a real run confirms them.

## Codex + Blender: never brief by hand
Always launch Blender jobs with `claude-setup/codex/run-codex-blender.ps1 -WorkDir <dir> -TaskFile <task.md> -Job <name>`.
It copies `BLENDER_BASE.md` (skill, lessons, windmill pipeline, gates, delivery rules) into the job and makes Codex read
it first, so nothing depends on anyone remembering. The task file only says WHAT to build and which refs.
New general rules go into BLENDER_BASE.md / roblox-lessons.md, not into one-off briefs.
