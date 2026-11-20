---
type: workflow
tags: [workflow, agents, codex]
status: active
updated: 2026-11-20
---
# Codex Agent (второй агент на подписке ChatGPT)

Часть [[Team]]. Claude Code вызывает официальный Codex CLI как дополнительного агента, когда он доступен.

## Где
- CLI встроен в Codex Desktop: `%LOCALAPPDATA%\OpenAI\Codex\bin\<hash>\codex.exe` (hash меняется при обновлении — искать `codex.exe` в этой папке). Версия 20.11: `codex-cli 0.153.4`.
- Отдельно ставить не нужно (Node/npm на компе нет). Авторизация — аккаунт ChatGPT владельца (`~/.codex/auth.json`), лимит — подписки ChatGPT.
- 20.11: владелец перелогинился (PowerShell: `& "$env:LOCALAPPDATA\OpenAI\Codex\bin\<hash>\codex.exe" login`), пробный запуск прошёл (read-only, ~13k токенов на короткий ответ). Claude не логинится за владельца.

## Как Claude его зовёт
```bash
codex exec --skip-git-repo-check -s read-only "задача"        # ревью, второе мнение, ресёрч
codex exec -s workspace-write -C <папка> "задача"            # правки в отдельной папке/ветке
codex exec -i screenshot.png "что не так с этим UI?"          # критика картинки
```
- Модель: по умолчанию из `~/.codex/config.toml` (сейчас `gpt-5.6-luna`, reasoning `medium`). Для сложного: `-c model_reasoning_effort="high"`. Модель выбирает Claude по задаче и по остатку лимита.
- Песочница: по умолчанию `read-only`. `workspace-write` — только в отдельной ветке/папке, никогда в живом плейсе и не в `main`.
- Никаких загрузок в Roblox и публикаций (как и для Claude: `rstudio-skills/claude-setup/NO-UPLOADS.md`).

## Когда звать
- Второе мнение по плану/коду кита ([[Starter Kit]]), ревью диффа.
- Визуальная критика UI/референсов (вместо или вместе с Gemini).
- Параллельная рутина, пока Claude занят Studio.
- Не звать для Studio MCP — у Codex нет доступа к Studio.

## Выводы
- Если CLI падает с `401 / could not be refreshed` — сказать владельцу перелогиниться, не обходить.
