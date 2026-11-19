---
type: workflow
tags: [workflow, setup, agent]
status: active
updated: 2026-11-19
---
# Desktop Agent Kickoff (Claude Code на компе + Studio)

## 1. Подготовка (один раз на каждом компе)
- [ ] Склонированы рядом: `studio-brain`, `rstudio-skills` (и при надобности игра).
- [ ] Скиллы и агенты скопированы в `~/.claude/skills` и `~/.claude/agents` (команды — в чате 19.11 / `rstudio-skills/claude-setup/README.md`).
- [ ] Roblox Studio открыт, встроенный MCP включён (Studio → Assistant/AI settings → MCP), Claude Code его видит (`/mcp`).
- [ ] (по надобности) Blender + Blender MCP.
- [ ] Claude Code открыт **в папке `studio-brain`**, модель Opus, `/usage` проверен.

## 2. Первое сообщение агенту (скопировать)
```
Ты мой геймдев-напарник. Прочитай CLAUDE.md (START HERE), Home.md, 04 Workflow/Team.md,
04 Workflow/Gamedev Priorities.md и 04 Workflow/Starter Kit.md.
Скажи коротко: что ты понял про цель, какие скиллы видишь установленными, видишь ли Roblox Studio через MCP.
Потом задача: Starter Kit v0. Сначала открой мою игру в Studio, найди системы, которые можно
перенести (сохранение, магазин, монетизация, ребёрты, HUD, ретеншн), и дай список: что берём как есть,
что дописать, что выкинуть. Ничего не строй, пока я не утвердлю список.
Правила: план перед действием, мой стиль кода (без комментариев, warn на ошибки, файл целиком),
ничего не загружать в Roblox, в конце каждого куска — запись в vault и git push.
```

## 3. Дальше
Утвердил список → агент собирает `rstudio-skills/roblox-starter-kit/` → тестовая мини-игра на ките ([[Game in 3 Days Pipeline]]) → ретро → правила в скиллы.
