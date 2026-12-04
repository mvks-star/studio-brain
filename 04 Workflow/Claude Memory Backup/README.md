---
type: workflow
tags: [claude, memory, backup]
status: active
updated: 2026-12-04
---
# Резервная копия памяти Claude (ноутбук → ПК)

Память Claude Code лежит **на каждом ПК отдельно** (`~/.claude/projects/<папка проекта>/memory/`) и в git не попадает. Здесь копия с ноутбука на 04.12.2026: правила владельца, которые Claude выучил (vault first, UI одна тема, загрузки, мониторы и т. д.).

**На новом ПК:** скажи Claude «восстанови память из vault». Claude:
1. сравнит эти файлы с `~/.claude/projects/<проект>/memory/`;
2. скопирует недостающие;
3. допишет строки в `MEMORY.md`, без дублей.

Главный файл — `MEMORY.md` (индекс). Связано: [[Home]], [[Task Router]].
