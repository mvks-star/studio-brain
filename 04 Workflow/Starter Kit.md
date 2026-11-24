---
type: workflow
tags: [workflow, starter-kit]
status: in-progress
updated: 2026-11-20
---
# Starter Kit (спека для десктоп-агента)

## v0 — статус (20.11)
Код написан: `rstudio-skills/roblox-starter-kit/` в ветке `starter-kit-v0` (отдельная папка `rstudio-skills-starter-kit`).

**Проверено в Studio 20.11** (плейс Unwrap THE Present, кит + Replica стоят там, тестовые модули удалены): загрузка профиля, Daily (+50, повтор = «Come back tomorrow»), код (+100, повтор отклонён), покупка (−100, повтор = «already own», не хватает валюты, мусор вместо id), leaderstats, Playtime раньше времени, клиент получает все изменения через Replica. После перезапуска сохранились монеты, предмет, код, playtime, день Daily.
**Не проверено** ❓: покупки за Robux (нужны ID продуктов), геймпассы, HUD (UIKit в плейс не ставили), бонус друзей, миграции.
Найдено и исправлено: Replica `Subscribe` молча ничего не делает, пока клиент не прислал `RequestData` → DataService ждёт `NewReadyPlayer`.
- Скелет: `SKILL.md`, один `Config`, `Format`, RemoteBank (TypedRemote внутри).
- `Boot` (сервер и клиент): сначала `Init` у всех модулей по очереди, потом `Start`. `ProcessReceipt` ставится только в `Marketplace:Start`, поэтому покупка не придёт раньше обработчика.
- `DataService`: ProfileStore + Replica. Все изменения через `DataService:Set` (сейв + клиент + leaderstats одним вызовом). `Migrations` (переименовать или вернуть валюту), ошибка загрузки = кик, профиль не трогается. Playtime каждые 30 с, `BindToClose` до 25 с.
- `Economy` (валюты по списку из Config, аналитика, бонус друзей с кэшем), `Shop` (проверки `typeof`, возврат денег при сбое).
- `Marketplace`: `RegisterProduct` / `Owns` / пассы в `Data.Passes`; `PurchaseIds` в профиле (последние 100) + `Save`; неизвестный продукт = `NotProcessedYet`, не донат.
- `Daily` (UTC, серия не сбрасывается), `Playtime` (за сессию), `Codes` (только сервер, срок годности).
- Клиент: `PlayerData` (`Get` / `Watch` поверх Replica), `Hud` на UIKit: валюты, 4 кнопки справа внизу (Shop, Daily, Gifts, Codes), окна.
- Библиотеки ставятся отдельно: ProfileStore (ServerStorage), Replica, UIKit.

## v1 — Settings, SFX, UIShine, Tutorial (20.11, проверено в Studio на Unwrap)
- **Windows**: кнопка с атрибутом `OpenWindow = "ИмяФрейма"` открывает/закрывает окно, `CloseBtn` закрывает. Работает с купленным UI-паком (`ScreenGui.Container.*UI`).
- **Settings**: строки собираются из `SettingsUI.ScrollingFrame.ToggleTemplate` купленного пака. Music / Sounds / Shine Effects. Сохраняются в профиле: после перезахода `Sounds = false` осталось.
- **Sfx**: клик на всех кнопках, комбо монет +1 полутон на каждую (проверено: 1.000 → 1.059 → … → 1.335, после паузы снова 1.000), группы SFX/Music, музыка-плейлист.
- **UIShine**: тег `Shine` + атрибуты (`ShinePreset` Soft/Sharp/Double, угол, ширина, скорость, пауза). Проход блика проверен по Offset; пресеты сделаны контрастнее (Soft был почти не виден на жёлтом).
- **Tutorial**: шаг хранится в профиле (продолжается после перезахода), сервер двигает только вперёд и сам проверяет зону. Типы шагов: Text, Button (`TutorialTarget`), Window, Zone. Использует UI и ассеты из TutorialSystem владельца (Information, Highlight, Arrow, TutorialBeam, 3D-стрелка). Пройден целиком: Welcome → Open the shop → Walk to the arrow → награда +100.
- В Unwrap оставлено для удобства тестов: атрибуты на кнопках Shop/Options, теги Shine на Invite и DevProduct, `workspace.TutorialPad`, звуки из плейса в Config, `KitHud = false`.
- QA-проверка перед публикацией — **не нужна** (решение владельца 20.11).

## Spin (20.11, проверено в Studio на Unwrap с покупным колесом)
- Спины = валюта `Spins` (первый бесплатный, паки 3/9 за Robux, можно давать кодами и в Daily). Бесплатный спин раз в час (`Data.Spin.NextFree`).
- Сервер сам выбирает сектор по весу, списывает спин и выдаёт награду одним вызовом. Проверено: стрелка встала на «250 Coins», сервер выдал ровно +250; без спинов колесо не крутится; бесплатный спин начислился после таймера; шансы 30% / 4% / 1% сходятся с весами.
- Колесо из покупного пака (`GUI.FRAMES.SpinWheel`) заполняется из Config: названия, проценты, иконки, «Spin (xN)», «Free in mm:ss», значок «!» (`BadgeFor = "Spins"`).
- В Unwrap оставлено: покупные LocalScript `init` и `Manager` выключены, кнопке Wheel дан `OpenWindow`.
- Названия секторов пиши коротко — в покупном колесе маленькое поле.

**Дальше:** Rebirth, челленджи (3 случайных задания из 10 на день), бонус за приглашение.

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

## Аудит: Cheese [Horror] (135288861776181, 19.11)
Тулбокс из `ReplicatedFirst` и Replica → [[Kit Libraries]]. Клиентские UI-модули прочитаны только по списку.

**Лучше, чем в Catch the Artist → основа кита**
- `PlayerController`: `AddCurrency`/`SpendCurrency` (белый список валют + аналитика), хуки `OnProfileLoaded`/`OnBeforeRelease`, Playtime коммитится каждые 30 с, `BindToClose` ждёт до 25 с, защита от двойного релиза.
- `MarketplaceController`: реестр `RegisterProduct(key, fn)`, `Owns(player, key)` с кэшем, атрибуты `Pass_<Key>`, `OnGamepassChanged`, несколько ID на один пасс.
- `RewardsConfig`/`MarketplaceConfig`/`EconomyConfig`/`OffersConfig` — правильная раскладка конфигов.
- Daily (UTC-день, из конфига), Playtime-награды (сервер проверяет время), `CodesService` (коды только на сервере, срок «2026-11-05», кулдаун), `OfferService` (оффер только тот, что сервер показал; StayGift на Esc), `AdRewardService` (реклама за награду через dev product), `Analytics`, `ToolSaverService`, `GroupVipService`.
- Клиент: `SettingsClient` + `SettingsConfig` (закрывает «Settings» из спеки), UIKit + UIMotion, Cutscene (Director/ScreenFX), CameraShake, HighlightController, `QA.PrepublishCheck` ❓ не читал.

**Проблемы (чинить в ките, в игре не трогать)**
- `Init` запускает все модули параллельно (`task.spawn`) → `ProcessReceipt` может прийти раньше, чем `CurrencyShopService` зарегистрирует пак; неизвестный продукт = «донат» → **покупка засчитана, монет нет**. В ките: последовательный старт (как в CTA `Initialize`).
- Квитанции помнятся только в памяти сервера → в ките добавить `PurchaseIds` в профиль (как в CTA).
- `GamepassService`: VIP по `player.Name` → по UserId.
- `TeleportService` = тач-телепорт внутри плейса, имя совпадает с Roblox-сервисом → переименовать (`TouchTeleport`).
- leaderstats `Cheese` нет в шаблоне (всегда 0); бонус друзей — тот же `IsFriendsWith` на каждый вызов.
- Дубли: 2× ProfileStore, 2× Satchel, 2× WindShake, 2× Fireworks, ZonePlus + QuickZone, `Tween` + `UIMotion.Tween`, Iris внутри SmartBone.

**Не берём:** Rat/Troll/Cheese/Halloween/Mode/Collectables/Hint/Puzzle/Lever/Valve/Elevator и тулы (фичи игры), `ScriptBackups`.

## Решения владельца по Cheese (19.11)
- **UIShine** — рантайма нет → пишем свой модуль, параметры из `ShineConfig` (Preset, Angle, Width, LoopDuration, Delay…), заменяет шайн в UIKit.
- **Marketplace** — структура Чиза (`RegisterProduct`, `Owns`, кэш пассов) + защита CTA (`PurchaseIds` в профиле, ждать загрузку данных, неизвестный продукт не «донат»). CTA и Cheese не трогаем.
- **Replica** — стандарт передачи данных клиенту, но код должен оставаться читабельным для владельца (простые обёртки, понятные имена).
- **Daily** — серия НЕ сбрасывается за пропуск (как в Чизе): награда ощущается щедрее, игрока не наказываем.
- **Libs** — RemoteBank/TypedRemote, ExpressivePrompts, TopbarPlus, QuickZone, CameraShake, Cutscene, Iris → [[Kit Libraries]].

## Код кита
- [[roblox-starter-kit — SKILL]] — инструкция
- Модули: [[Code Index#roblox-starter-kit]]

## Производительность (23.11)
Оптимизация моделей, Lag Hunt (один дешёвый агент) и защита remotes → `rstudio-skills/roblox-starter-kit/reference/performance.md`. Источник: [[TikTok — Batch 2026-11-23]].

## Бэклог кита (владелец, 24.11) — с условиями «когда нужно»
Пишу так, чтобы любая сессия поняла, что имелось в виду. ⚠️ Методики ниже — идеи владельца, **не проверены**.

| Что | Что это для игрока | Откуда брать | Когда делать |
|---|---|---|---|
| **Лидерборды** | Доски «топ-10» в мире + манекены топ-3 в скинах игроков | Cheese `LeaderboardManager` → `kit/.../Leaderboard.luau` (✅ 24.11, не тестирован); модель `assets/LeaderboardBoard.rbxm` (✅ 24.11, дизайн «сырный» — брать SurfaceGui и риг, оформление менять) | сразу, универсально |
| **Ребёрты** | Сбросить прогресс → постоянный множитель | писать | универсально |
| **Задания** | Каждый день игроку даются случайные задания из пула (сколько влезет во фрейм, пул любой): «сыграй 5 раундов», «заработай 1000» → награда | Catch the Artist `QuestsManager` + его окно заданий | когда откроем CTA |
| **Офферы после неудач** | После 2–3 смертей/проигрышей всплывает предложение преимущества (платно или бесплатно) | Cheese `OfferService` (JailRat каждые 3 смерти) + CTA | когда откроем CTA |
| **«Подарок, чтобы остался» (Esc)** | Игрок открыл меню выхода → бесплатный **временный** буст; цель — остаться и доиграть, пока буст не кончится. Включать особенно если по статистике короткие сессии / мало плейтайма | Cheese `OfferService` StayGift | когда откроем CTA; приоритет, если сессии короткие |
| **Бустеры на время** | Купил/получил буст (удача, монеты ×2 и т.д.) на N минут; список активных бустеров с таймером справа внизу или в топбаре, отсортирован; на иконке ×N или особая картинка, понятно что даёт | писать | универсально |
| **Подсказка при наведении (UIKit)** | Навёл мышку / зажал пальцем на элемент → рядом плавно появляется небольшая панель с подробностями (напр. у бустера: какой ×, мини-описание). ПК и телефон | писать в `roblox-ui-designer` UIKit | вместе с бустерами |
| **Пакет библиотек одной установкой** | — (для разработки) | список в [[Kit Libraries]] | универсально |
| **Матчмейкинг + телепорт** | Пад на N игроков → все вместе на отдельный сервер в раунд → назад в лобби | архитектура Catch the Artist | когда откроем CTA |
| **«Сочность»** | Всплывающие «+N» при наградах, кнопки «пружинят» при нажатии, окна открываются с анимацией, монетки летят к счётчику, лёгкая тряска | `roblox-ui-motion` (UIMotion) | универсально |
| Админ-панель (Iris, по UserId) | — | Catch the Artist | ⏸ только если игра 500–1 000+ игроков |
| Админ-абузы / события | Погода, мутации, временные множители для всего сервера | писать | ⏸ только если 2–10 тыс.+ игроков |

**Дополнения 24.11:** офферы и методики монетизации (инвайт, оффер перед игрой, продление времени, спец-офферы −50% с ротацией, Roblox Plus цены) → [[Monetization Tricks]]. Для офферов нужен **модульный фрейм** (в CTA: `GUI.LimitedOfferFrame` + кнопки в `HUD.RightBtns`) — сохранить его дизайн в кит ❓ (владелец экспортирует `.rbxm`).

**Матчмейкинг — идеи владельца 24.11 (не тестировано):**
- **Пати:** лидер собирает пати (напр. 3 игрока); остальные могут заниматься чем угодно (обби и т.п.), лидер стоит в очереди — засчитывается вся пати; либо лидер касается телепорта — переносит всех; не-лидер в пати в телепорт зайти сам не может. Простая своя система пати.
- **Варианты матча:** режимы (соло / дуо / трио / квад / другие), время, количество раундов (если матчмейкинг свой); серверы **только с войс-чатом** / без.
- Возможно одно окно выбора всего этого.
- **Магазин:** структура и правила — [[Shop UI Reference (2026-11-24)]]; коды — в конце магазина, не в настройках. GUI Catch the Artist целиком: `rstudio-skills/roblox-starter-kit/assets/CatchTheArtistFrames.rbxm`.
