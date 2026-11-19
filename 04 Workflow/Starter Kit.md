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

**Дописать**
- `PlayerController` → `DataService`: шаблон из Config; не удалять предметы, которых нет в конфиге (сейчас стулья стираются); id пассов из `ProductsConfig`, а не хардкод; друзья кэшем на join/leave, а не `IsFriendsWith` на каждый `AddCash`; `PlayTime`/`Playtime` расходятся ❓.
- `MarketplaceController` → хендлеры из конфига, без Wisp/Imposter, без хардкода `GAMEPASS_NOTIFICATIONS`.
- `DailyRewardsManager`, `RewardsManager` (группа) → награды и GROUP_ID в Config.
- `QuestsManager` → размер пула/кол-во из Config (спека: 3 из 10, 24 ч).
- Магазин за валюту (`onBuyItem` в LobbyService) → отдельный `ShopService` + `typeof` проверки аргументов.
- `ShopHandler`/`HUDButtons` → завязаны на конкретные фреймы, пересобрать на UIKit mobile-first.

**Нет вообще (писать):** Rebirth, спин (1 ч), Settings (звук/музыка), SFX с повышением тона, общий Onboarding.

**Выкинуть из кита:** `Modules/Unused` (ByteNet, Janitor…), Iris, WispPack, бэкапы, Admin/Report, Lobby/Matchmaking/Practice/Obby, EasyRagdoll, AnimationManager, ImposterOdds.
