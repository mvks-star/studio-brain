---
type: resume
tags: [resume, inventory, ui, ragdoll-sledding]
status: active
updated: 2026-11-28
---
# RESUME 28.11 — остановились на инвентаре v2 (читать первым)

Связано: [[Systems Roadmap]], [[Ragdoll Sledding]]

## Сделано
- **Уроки UI** в скилле `roblox-ui-designer` (rstudio-skills `860ea01`) и в памяти:
  - фреймы заранее собраны в StarterGui, скрипт только подключает;
  - все блики обрезаны по границам;
  - в шапке нет непонятных цифр;
  - кнопки под жанр: в одно-слотовом инвентаре только EQUIP / EQUIPPED, без Equip Best, Unequip All, Delete.
- **Инвентарь v2 в плейсе Ragdoll Sledding (Studio, НЕ сохранён):**
  - `StarterGui.Inventory`: готовое окно `Window` (Visible = false), плитка `Open` слева, `Body.Grid.Template` (карточка с Tile.Value и Hit), `Body.Details` (Rarity, Preview, ItemName, Stats с полосками, Equip);
  - код сборки окна: `03 References/files/ragdoll-sledding/inventory/build_inventory_frame.luau`;
  - клиент `StarterPlayerScripts.Kit.Modules.Inventory` переписан: находит окно, клонирует Template, только подключает;
  - сервер `Services.Inventory`: в RemoteBank только действие `Equip`, Delete/UnequipAll/EquipBest убраны из запросов клиента (EquipBest остался внутри для стартовой экипировки);
  - `InventoryConfig`: только Sleds + Trails, бусты убраны.
- В edit-режиме окно проверено (скрин без наложений).

## Не закончено
1. **Play-тест v2 не завершён.** В последнем запуске оказались **выключены `ServerScriptService.Kit.Boot` (Enabled = false)**. Не Claude — уточнить у владельца, специально ли. Включал только внутри Play для проверки: данные загрузились. Сам клик по окну ещё не проверен.
2. Синхронизировать v2 в rstudio-skills (`roblox-starter-kit`), там пока v1 (`956919e`).
3. Скрины v2 → vault + показать владельцу. Владелец сохраняет плейс сам.
4. Старый UIKit в плейсе: обновить до версии из скилла, если появится способ вставить файл.
5. Дальше по [[Systems Roadmap]]: квесты из Catch the Artist или социальные награды.
