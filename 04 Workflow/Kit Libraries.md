---
type: workflow
tags: [workflow, starter-kit, libraries]
status: draft
updated: 2026-11-19
---
# Kit Libraries (тулбокс из Cheese ReplicatedFirst)

Часть [[Starter Kit]]. Источник: Cheese [Horror] 135288861776181, `ReplicatedFirst`, прочитано через Studio MCP 19.11. Описание назначения — от владельца.

| Модуль | Что делает | Вердикт | Чтобы подходил под любую игру |
|---|---|---|---|
| ObjectShine | клиентский блик по Model/BasePart (`NormalShine`, `DoubleShine`, `:Destroy()`, `ActivationDistance`) | ✅ берём | `Wobble` — демо-скрипт под «Bee» → сделать опцией модуля; запуск по тегу `Shine` + атрибуты |
| UIShine | `CanvasGroup` ShineOverlay + `ShineConfig` (атрибуты: Preset, Angle, Width, LoopDuration…) | ✅ заменить шайн в UIKit | рантайм-скрипта нет, есть только плагин `UIShineEffect` ❓ |
| Scratch Module V1 | `UIEffects`: Burn (сгорание UI) и Scratch (скретч-карта), `effect:Wait()` | ✅ берём | положить в `ReplicatedStorage`, демо-GUI убрать |
| TutorialSystem | стадии (`Order`), 3D-стрелка над игроком, GUI-стрелка к краю экрана, подсветка фрейма, typewriter-текст | ✅ берём, переписать обвязку | см. ниже |
| SatchelLoader | замена стандартного бэкпака | ✅ берём | **2 копии** (`ReplicatedFirst` и `Workspace`) — оставить одну; в Config `Backpack = "Satchel" \| "Default" \| "None"` |
| Fireworks | салют | ✅ слить 2 версии в одну | у RF-версии баг: сервер вызывает `FireClient(object)` без игрока; версия из Tutorial лучше (дуга, звуки, цвет без повтора) |
| NoobPath | быстрый pathfinding для NPC (MIT, v1.811) | ✅ как есть | — |
| SimplePath | тяжелее, но проверенный pathfinding | ✅ как есть (альтернатива) | — |
| ProfileStore | сохранение (loleris), золотой стандарт | ✅ только `ServerStorage` | **копия лежит в `ReplicatedFirst`** — клиент её видит; удалить |
| Replica | репликация данных сервер → клиент (MAD Studio) | ➕ добавить | см. ниже |
| SmartBone | физика костей: хвосты, волосы, ткань, антенны | ✅ как есть | внутри своя копия Iris — не путать с основной |
| WindShake | ветер для листвы/частей по тегу `WindShake` | ✅ как есть | **2 копии** (RF и `ReplicatedStorage.Modules`) — оставить одну |
| DistanceFade | «силовое поле» границы зоны, проявляется при приближении | ⚙️ опционально | `Hexagon` — демо под грани «1»…«7»; сделать по тегу + Config; `Step()` каждый кадр → выключать вне зоны |

## TutorialSystem — что мешает переносу
- Ждёт то, чего в Cheese нет: `ReplicatedStorage.Shared.Data` (реактивные данные `Data.TutorialStage()` + `.Changed`), `Data.Template`, `Types`, `Packages.Trove/Signal/Zone`, `PlayerGui.GameUI` (Highlight/Arrow/Information), `ReplicatedStorage.Stages`, ремоут `AdvanceStage`, `workspace.Visuals`.
- Клиент сам шлёт `AdvanceStage(±1)` → сервер верит. В ките сервер двигает стадию только вперёд и по проверке (зона, покупка, открытие фрейма).
- Стадии-примеры (`EquipTool`…`CloseUpgrade`) завязаны на демо-мир (`workspace.Follow`, `GameUI.Frames.Upgrade`).
- План: `TutorialStage` в профиле → клиенту через Replica; UI строит кит; стадии — шаблоны в Config.

## Replica — как работает (из исходников, репо MadStudioRoblox/Replica)
Сервер владеет состоянием, клиент только читает. Ставится: `ReplicaServer` в `ServerScriptService`, `ReplicaClient` + `ReplicaShared` в `ReplicatedStorage`.
- **Сервер:** `Token("PlayerData")` (один раз на имя) → `Replica.New({ Token, Tags = { UserId = … }, Data = profile.Data })`.
  - Видимость: `:Subscribe(player)` (только этому игроку), `:Replicate()` (всем), `:Unsubscribe`, `:DestroyFor`.
  - Изменения только через сеттеры: `:Set({"Coins"}, 100)`, `:SetValues(path, {…})`, `:TableInsert`, `:TableRemove`, `:Write("Fn", …)` (WriteLib).
  - Ещё: `:FireClient`, `:BindToInstance`, `:SetParent`, `:Destroy`.
- **Клиент:** `ReplicaClient.RequestData()` один раз; `ReplicaClient.OnNew("PlayerData", function(replica) … end)`; `replica.Data.Coins`; `replica:OnSet({"Coins"}, fn(new, old))`; `replica:OnChange(fn(action, path, …))`; `replica:FireServer(...)`.
- **Связка с ProfileStore** (так задумано автором): `Data = profile.Data`, тогда сеттеры Replica меняют и сохранение, и клиента одним вызовом.
- Ограничения: без «дырявых» массивов и ключей не-строк/чисел (как у RemoteEvent). Готовой документации API нет, только заголовки файлов.
- **Выводы:** заменяет атрибуты игрока (`Pass_*`, валюты, `DailyDay`…) и `SyncInventory`. UI подписывается на путь и обновляется сам.

## ReplicatedStorage (Cheese) — что берём
- **RemoteBank + TypedRemote** — `TypedRemote` лежит *внутри* `RemoteBank`, поэтому не зависит от папки (`require(script.TypedRemote)`), никаких `Utilities`. `RemoteBank` = один список `Name = TypedRemote.event("Name")` / `.func` / `.unreliable`. Сервер создаёт ремоуты внутри модуля, клиент ждёт их (`WaitForChild`, 30 с). Стандарт кита.
- **CameraShake** — тряска камеры (удар, рык, взрыв), каждый кадр после камеры, работает и в катсценах. ✅
- **Cutscene** (Director + ScreenFX + Scenes) — модуль для скилла [[roblox-cutscenes]]. ✅
- **ExpressivePrompts** — красивые ProximityPrompt; нужен в ~70–80% игр. ✅ обязательный
- **QuickZone** — зоны, быстрее ZonePlus. ✅ стандарт; ZonePlus только как запасной.
- **TopbarPlus** — кнопки в топбаре, ~80–90% игр. ✅ обязательный
- **Iris** — дебаг/админ-панель (уже в [[Starter Kit]]). ✅
- **EffectUtility** — `SetHighlight`, `BounceScale` и мелочь. ⚙️ разобрать по модулям (Highlight → HighlightController), целиком не брать.
- Остальное (Tween-либа, Notifications, UIManager Чиза) — сверить с UIKit/UIMotion при сборке, дубли не тащить.

## StarterGui (UI-пак, Unwrap THE Present, 20.11)
Источник: плейс Unwrap THE Present (129071034452318), `StarterGui`, прочитано через Studio MCP. Комментарии в модулях на французском.
- **FormatNumber** — `Format(n)` → `1,234,567` (запятые), `FormatCompact(n, decimals)` → `1.5K`, до `Noh` (10^153). ✅ влито в кит: `Kit.Format.Commas`, `Kit.Format.Number` (длинный список суффиксов), плюс `Format.Time`.
- **SpinWheel** (покупной) — красивая анимация (поворот к сектору, тик на каждом секторе, качание стрелки, зум камеры, затемнение), но сломан: нет `Products`/`Items`/звуков, требует несуществующие `ReplicatedStorage.SpinWheel`/`NotificationService`, награду выдаёт отдельный `ClaimReward` от клиента (абуз). ⚙️ анимация взята как ориентир, логика переписана в ките (`Spin`).
- **RewardScreen** — экран «предмет получен» (полоска, иконка, «нажми чтобы продолжить»). ⚙️ кит вызывает его, если есть; в паке не хватает звука `Unlock` → зависает, кит через 2 с показывает уведомление.
- **Confetti** — конфетти вокруг персонажа + экранные. ⚙️ не проверял.
- Кнопки пака: `Active = false` → `Activated` не срабатывает. В ките всё вешается через `Path.OnPress`.

## Иконки
- 1 022 иконки с `rbxassetid` (валюта, предметы, питомцы, UI, соцсети): [[External Skills]] → `05 Sources/External Skills/stud-ui-clean/icon-catalog.md` (MIT). Брать вариант `1st Outline`.
