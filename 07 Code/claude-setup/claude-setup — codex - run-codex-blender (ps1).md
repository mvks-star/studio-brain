---
type: code
tags: [code, ps1]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/claude-setup/codex/run-codex-blender.ps1"
lines: 17
---
> Код из `rstudio-skills/claude-setup/codex/run-codex-blender.ps1` (2026-12-06, 62ff3a5, 17 строк). Карточка: [[claude-setup]] · Репозиторий: [[rstudio-skills]]

```powershell
param(
  [Parameter(Mandatory)][string]$WorkDir,
  [Parameter(Mandatory)][string]$TaskFile,
  [string]$Job = "job",
  [string]$Effort = "high"
)
$base = Join-Path $PSScriptRoot "BLENDER_BASE.md"
if (-not (Test-Path $base)) { throw "BLENDER_BASE.md missing" }
if (-not (Test-Path (Join-Path $WorkDir $TaskFile))) { throw "Task file not found: $TaskFile" }
$codex = Get-ChildItem "$env:LOCALAPPDATA\OpenAI\Codex\bin" -Recurse -Filter codex.exe | Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
if (-not $codex) { throw "codex.exe not found" }
Copy-Item $base (Join-Path $WorkDir "BLENDER_BASE.md") -Force
New-Item -ItemType Directory -Force (Join-Path $WorkDir "codex_work") | Out-Null
$prompt = "First read BLENDER_BASE.md (mandatory rules, follow all of them), then read $TaskFile and do it. Report to codex_work/REPORT_$Job.md, keep codex_work/LESSONS_$Job.md as you go, and finish with codex_work/SKILL_UPGRADES_$Job.md."
$log = Join-Path $WorkDir "codex_work\codex_log_$Job.txt"
$null | & $codex exec --skip-git-repo-check -s workspace-write -C $WorkDir -c "model_reasoning_effort=$Effort" $prompt *> $log
```
