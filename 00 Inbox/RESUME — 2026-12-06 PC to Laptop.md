---
type: resume
tags: [resume, ui, akiedev, strokes]
status: active
updated: 2026-12-06
---
# RESUME 6.12 — переезд ПК → ноутбук (читать первым)

Прошлый: [[RESUME — 2026-12-04 Laptop to PC]].

## На ноуте сначала
1. `git pull` в **studio-brain** и **rstudio-skills** (всё запушено 6.12).
2. Скопировать скиллы из `rstudio-skills` в `~/.claude/skills` — минимум `roblox-ui-designer` (новый `UIKit.luau` с `EvenStrokes`), `video-breakdown`, `roblox-image-gen`, `roblox-vfx`, `roblox-map-builder`.
3. Antigravity CLI (`agy`) стоит только на ПК — см. [[Antigravity CLI (agy)]].

## Сделано 6.12
- Разбор 31 поста X: [[X Posts 2026-12-06]]; RoDesigner = платный MCP, **не покупаем**.
- **AkieDev в теме Studs** ([[AkieDev — шесть окон в теме Studs]]), Ragdoll Sledding (сохранён, версия 64):
  - партия 1 `StarterGui.AkieDevSix` — **одобрена владельцем**;
  - партия 2 `StarterGui.AkieDevBatch2` (Codes, Settings, Admin, Server Message, Stats, Rarity bar) — ждёт ок.
- Снимки `06 Skills` / `07 Code` пересняты; ресёрч [[Secret Methods 2026-12-06]].

## НЕ сделано — первым делом (замечание владельца 6.12)
**Обводки UIStroke разной толщины**: ScaledSize считает толщину от меньшей стороны родителя, поэтому большие рамки/колодцы (Inset) толще кнопок (замер Summon Weather: колодец 8 px, кнопки 3 px, плитки 1.4 px).
- В скилле уже есть `UIKit.EvenStrokes(window)` (`kit/UIKit.luau`, коммит 6.12) — одна толщина в пикселях на всё окно.
- Осталось: в Studio обновить модуль `ReplicatedStorage.Modules.UIKit` из файла скилла → для каждого окна в `AkieDevSix` и `AkieDevBatch2` вызвать `K.WithVisible(w, function() K.EvenStrokes(w) end)` (ScreenGui включить на время) → скрин до/после → сохранить плейс. Потом вызвать `EvenStrokes` в конце обоих скриптов `kit/examples/build_akiedev_*.luau`.
- Студия отключилась до этого шага (6.12), в плейсе обводки ещё старые.

## Следующее по списку владельца
- KarmaIsABad (новогодний пак): Daily Reward, Upgrade Tree, Gears Shop, Limited Time Items — только раскладка, вид Studs.
- Иконки Gvesster (`roblox-image-gen`), сравнение со скиллом lihfolk, Frost Lance (VFX) — «да» от владельца 6.12.
- Завтра: честная оценка скиллов (✅/⚠️/❌).