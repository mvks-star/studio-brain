---
type: reference
tags: [reference, vault, discord]
status: inbox
updated: 2026-11-21
source: "Discord, канал-индекс ресурсов (пост с промптом для Claude)"
platform: discord
---
# Discord — Vault Master Prompt

Источник: Discord-пост «prompt to give to claude, it will research and update the vault automatically» + ссылка на сервер `https://discord.gg/robloxstudio` («сервер для ресёрча, бери референсы оттуда»). Прислано: 2026-11-21. Разбор: [[Reference Intake]] · План: [[Next — Discord batch 2026-11-21]]

## Что это (своими словами)
Большой промпт, который просит Claude построить «нейро-граф» vault обо всей Roblox-разработке:
- Папки по темам (PARA): MOC-хабы, Luau/компилятор, движок и DataModel, сеть/безопасность/буферы, UI (Fusion, React-Lua…), фреймворки и тулчейн (Rojo, Wally, Selene, StyLua, ProfileService, Open Cloud, CI), игровые системы и алгоритмы, производительность (Parallel Luau, MicroProfiler, StreamingEnabled), монетизация/аналитика/комплаенс, ресурсы сообщества (DevForum, модули, баги движка).
- Правила: атомарные заметки, 8–15 вики-ссылок в каждой, строгий YAML (aliases, tags, type: concept/api/framework/code-pattern/forum-archive/architecture, status).
- Совет автора: кормить Claude живыми девами с Discord/DevForum, которые каждый день показывают работы; требовать полезную инфу, а не воду.

## Факты
- Сервер: `https://discord.gg/robloxstudio` — шоукейсы девов каждый день ❓ (не открывали).

## Выводы (предварительно, обсудить с владельцем)
- **Берём:** тематические хабы под движок — у нас пока нет разделов «сеть/безопасность», «производительность», «тулчейн», «движок/DataModel». Их стоит завести как MOC, наполняя из реальных источников (наш код, DevForum, доки Roblox).
- **Берём:** поля `aliases` и `type` (concept/api/framework/code-pattern) — полезны для поиска.
- **Не берём:** «8–15 ссылок в каждой заметке» как правило — это раздувает граф ради красоты; связь должна быть настоящей.
- **Не берём:** заполнять vault «из головы модели» без источников — получится уверенная, но непроверенная вода. У нас правило: факт — со ссылкой, иначе ❓ (см. CLAUDE.md).
- Discord-сервер — хороший источник референсов: владелец присылает посты, Claude складывает по [[Reference Intake]].
