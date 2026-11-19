---
type: workflow
tags: [workflow, starter-kit]
status: todo
updated: 2026-11-19
---
# Starter Kit (спека для десктоп-агента)

Цель: новая игра стартует на ~60–70% готовой — меняем только core loop, тему и `Config`. См. [[Quality Strategy]].

## Где живёт
- Код — новый скилл `rstudio-skills/roblox-starter-kit/` (по образцу UIKit: `SKILL.md` + `kit/*.luau` + `README`), чтобы ставить в любую игру одной командой.
- Источник систем: существующие игры пользователя (Catch the Artist, Cheese Horror) — **переносить проверенное, а не писать с нуля**.

## Модули (config-driven, один `Config` на игру)
| Модуль | Требования |
|---|---|
| Data | сохранение с ретраями; **никогда не вайпать профиль при ошибке загрузки**; автосейв + сейв при выходе |
| Economy / Shop | валюта, магазин, **сервер проверяет каждую покупку и выплату** |
| Monetization | game passes, dev products, ProcessReceipt без двойной выдачи; дешёвый первый товар, стартер-пак |
| Rebirth | сброс → постоянный множитель |
| Retention | ежедневная награда, спин (1 ч), 3 из 10 челленджей (24 ч), бонус за друзей + инвайт |
| HUD | UIKit, mobile-first (Scale, ~4 кнопки, главная справа внизу), `ui-resources-tips.md` |
| Feedback | SFX-менеджер (повышение тона на сериях), `+N` числа, лёгкий шейк, саспенс награды ([[Game Feel]]) |
| Onboarding | подсветка «что нажать», без стен текста ([[First Minute Checklist]]) |
| Analytics | funnel events на шаги первой минуты |
| Settings | звук/музыка вкл-выкл |

## Готово, когда
Пустой плейс + кит + свой `Config` → играбельный цикл (действие → награда → апгрейд → магазин → сейв) **меньше чем за 1 час**.

## Стиль кода пользователя
Без комментариев (или 1 строка), `warn()` на ошибки, `print()` только отладка, файл целиком.

## Аудит: Catch the Artist (лобби 129928276175025, 19.11)
Прочитано через Studio MCP. Ждёт утверждения, ничего не строили.

**Берём как есть**
- `Initialize` (require + `:Init()` в xpcall, `FailedModules`), `RemoteBank` + `TypedRemote`, `Configs/` как Package.
- `MarketplaceController`: ProcessReceipt с `PurchaseIds` (100), хендлеры, эффекты в `task.spawn`, подарки через серверный intent.
- `FunnelTracker` (сессия через телепорты, onboarding-funnel), `AddCash` → `LogEconomyEvent`.
- `NotifyModule`, `SoundController` (дакинг музыки), `UIManager`, `CashAnimation`, `FormatNumber`.

**Дописать — в КИТЕ, не в игре** (Catch the Artist не трогаем, решения владельца 19.11)
- `PlayerController` → `DataService`:
  - удалённые/переименованные предметы: не стирать из профиля, а в Config `Migrations = { OldId = "NewId" | false }` (false = вернуть цену валютой); неизвестные id просто скрывать при чтении.
  - id пассов только из `ProductsConfig`.
  - бонус за друзей: кэш на join/leave вместо `IsFriendsWith` на каждый `AddCash`.
  - Playtime хранит `DataService` (это сохраняемое число), `FunnelTracker` только логирует шаги.
- `MarketplaceController` — **не трогать**, берём как есть. Wisp-хуки опциональны (через `FindFirstChild`).
- Награды (daily, группа) → Config. Config = Package, если у игры 2+ плейса.
- `QuestsManager` → пул/кол-во в Config (опционально).
- `ShopService` (покупка за валюту) отдельно + `typeof` проверки — ✅ одобрено.
- UI: логика каждого фрейма — свой модуль (Shop, Daily, Quests…), HUD только открывает их.

**Нет вообще (писать):** Rebirth, спин (1 ч), Settings (звук/музыка), SFX с повышением тона.

**Берём из других источников**
- Библиотеки — из Cheese Escape.
- Туториал — хорошую систему даст владелец.
- Iris — оставить как дев-инструмент (ручной дебаг, админ-панель).
- Матчмейкинг + телепорт (пад на N игроков → reserved server → раунд) — опциональный модуль для игр с раундами.

**Заметка:** WispPack (не наш код) — идея по маркетингу хорошая, реализация слабая. Не удалять.

**Выкинуть из кита:** `Modules/Unused` (ByteNet, Janitor…), бэкапы, Admin/Report (кроме того, что пойдёт в Iris), Practice/Obby, EasyRagdoll, AnimationManager, ImposterOdds.
