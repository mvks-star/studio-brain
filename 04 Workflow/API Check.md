---
type: workflow
tags: [workflow, luau, api, docs]
status: active
updated: 2026-11-21
source: "Решение владельца 21.11: только официальная документация Roblox"
---
# API Check — когда сверяться с документацией

Источник правды — **официальная документация Roblox** (create.roblox.com/docs). Чужие списки «старое → новое» не ведём. Связано: [[External Skills]], [[Starter Kit]].

## Когда проверять (не каждый раз)
- Не уверен, что метод/свойство существует или не устарело.
- Код упал с ошибкой про API или ведёт себя странно.
- Деньги, данные игрока, безопасность (MarketplaceService, DataStore, Remote).
- Новый сервис, которого ещё не было в наших скиллах/ките.

Знакомые API из кита и скиллов — не проверять.

## Как
1. Studio MCP: скилл `rbx-docs-search` (`get_roblox_skill`) → поиск по Engine API.
2. Или страница класса: `create.roblox.com/docs/reference/engine/classes/<Class>`.
3. Нашёл расхождение → одна строка в «Уже проверено» ниже, чтобы не искать снова.

## Уже проверено
| Дата | API | Вывод |
|---|---|---|
| 2026-11-21 | `ContentProvider:PreloadAsync` со строками id | из MCP-кода пишет Failure, хотя картинки грузятся; проверять `IsLoaded` |
| 2026-11-21 | `MeshPart.MeshId` в игре | менять нельзя; шаблон через `AssetService:CreateMeshPartAsync` в Edit, в игре — `Clone` |
| 2026-11-21 | `BillboardGui.AlwaysOnTop` для глоу | глоу пропал; от обрезки землёй — `StudsOffset` по Z |
