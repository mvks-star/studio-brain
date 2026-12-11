# Find the Meme — что перенести в основную игру (10–11.12.2026)

Изменения сделаны в рабочей копии плейса. Ниже всё, что нужно перенести: что добавлено, что изменено, где лежит и как проверить.
Пути даны как в Explorer. Перед каждым изменённым скриптом снят бэкап в `ServerStorage.UIBackups` (список в конце), поэтому разницу можно сравнить.

## Коротко
1. **Производительность (10.12):** тени у мелочи, `MaxDistance` у GUI в мире, анимация витрин перенесена на клиент, стриминг 400, общий скрипт UI-анимаций.
2. **Платные подсказки (11.12):** у 83 мемов есть `betterHint` (точная подсказка за Robux).
3. **Новый ивент «Jupiter Incident» (`MoonNight`), 11.12:** ночь, низкая гравитация, лунные порталы, метеориты, летающие ключи, лунная пушка стреляет в портал, из него выходит Secret или OG. Сюда же: катсцена, атмосферные VFX, табличка над пушкой.
4. **Пружины** (Gravity Coil, Rainbow Coil, Green Balloon) считают силу от текущей гравитации, иначе в ивенте игрока уносит вверх.

---

## 1. Производительность (10.12)

| Что | Где | Как перенести |
|---|---|---|
| Тени выключены у 1985 мелких деталей (< 4 studs) | детали в `Workspace` с атрибутом `PerfShadowOff` | Детали уже в карте: если карта переносится целиком, ничего делать не надо. Иначе пройтись скриптом: `CastShadow = false` у деталей < 4 studs |
| `MaxDistance = 120` у 109 BillboardGui в мире, 9 в шаблонах спавна и 110 SurfaceGui на клавишах обби | атрибут `PerfOrigMaxDistance` хранит старое значение | то же самое |
| Покачивание 9 витрин пассов и NyanCat перенесено с сервера на клиент | новый `StarterPlayer.StarterPlayerScripts.WorldMotion`, теги `FloatBob` (9) и `SwingX` (1) | Перенести скрипт и теги; удалить старые серверные `Rotation`-скрипты в витринах `Workspace.Gamepasses` и `BrainrotsNoTunnel.NyanCat.Script` (оригиналы в `UIBackups.ServerMotionScripts_20261210`) |
| Стриминг | `Workspace.StreamingTargetRadius` 1024 → **400** | Свойство Workspace |
| Подгрузка зоны перед телепортом | `RequestStreamAroundAsync` добавлен в `LocationTeleports`, `ShailushaiTeleport`, `SpawnTeleportClient` | Перенести скрипты. ⚠ В плейсе **два** `SpawnTeleportClient`, и правка есть только в одном: проверить второй |
| 19 одинаковых UI-скриптов (радужный градиент, блик) заменены на один | новый `StarterPlayerScripts.UIAnimations` | Перенести скрипт, удалить 19 старых (оригиналы в `UIBackups.GuiScripts_Optimize_20261210`) |

Не делали: `CanTouch`/`CanCollide` у декора (решение владельца) и склейку деталей.

## 2. Платные подсказки (11.12)
- `ReplicatedStorage.BrainrotConfig`: у 83 мемов новые `betterHint` (подсказка по месту на карте, почти точная) и `buyHint = true`. Time Bunny пропущен (решение владельца), у O Cat остался прежний free hint.
- Механика покупки не менялась: кнопка BestHint в Index → продукт Hint → папка `betterHintsBought`.
- Перенос: заменить `BrainrotConfig` целиком (старый в `UIBackups.BrainrotConfig_beforeHints_20261211`). Если в основной игре конфиг успел поменяться, переносить только поля `betterHint` и `buyHint`.

## 3. Ивент «Jupiter Incident» (`MoonNight`)

### Как играется
- Старт: ночь, своё небо (луна, Юпитер), музыка; гравитация 196.2 → 50.
- Старые туннели уезжают вниз, а на их месте поднимаются лунные порталы, с обеих сторон.
- По очереди падают 4 метеорита, у каждого огонь и удар.
- По карте летают золотые ключи, без коллизий, по плавной хаотичной траектории. Ключ берётся касанием.
- Когда собрано нужное число ключей: пушка заряжается и бьёт лучом в портал у Like board, из портала выходит Secret (90%) или OG (10%). Затем новый раунд, и так до конца ивента.
- Катсцена выстрела (~6 с) проигрывается только на первом выстреле за ивент.
- В конце всё возвращается: свет, небо, гравитация, туннели, трава, музыка.

### Новые объекты (перенести целиком)
| Путь | Что это |
|---|---|
| `ReplicatedStorage.Events.MoonNight` (папка) | Все ассеты ивента: `Cannon` (пушка на острове над центром), `PortalA` (у Like board, сюда стреляет пушка), `PortalB` (другой конец), `Meteor` (шаблон, 4 копии по карте), `KeyTemplate` (ключ), `CannonBoard` (BillboardGui над пушкой), `PickupPopup` (BillboardGui «+1 🔑»), `Sky3D` (Юпитер и луна), `MoonSky` (Sky), `MoonFX` (атмосферные частицы), `Sounds` |
| `ReplicatedStorage.Modules.MoonKeyMath` | Общая формула полёта ключей (по ней двигает клиент и проверяет сервер) |
| `ReplicatedStorage.Modules.Cutscene` (+ `Director`, `ScreenFX`, папка `Scenes` со сценой `MoonCannonShot`) и `ReplicatedStorage.Modules.CameraShake` | Кит катсцен. ⚠ В `Director:Shot` исправлена ошибка: кадр с `Time = 0` теперь ставится сразу |
| `ServerScriptService.Events.MoonNight` (ModuleScript) | Серверная логика ивента. Настройки в таблице `CFG` в начале файла: гравитация, число ключей, шанс OG, места метеоритов и т.д. |
| `StarterPlayer.StarterPlayerScripts.MoonNightClient` (LocalScript) | Всё визуальное на клиенте: палитра травы, ключи, пушка, табличка, VFX, метеориты, катсцена, прыжок, атмосфера у камеры |

Создаются сами при запуске (переносить не надо): `ReplicatedStorage.MoonNightRemote` (RemoteEvent), `ServerStorage.SpawnBrainrotNamed` (BindableEvent), во время ивента `Workspace.MoonNightWorld`, `MoonKeysLocal`, `MoonNightFX`.

### Изменённые существующие скрипты
| Скрипт | Что изменено | Бэкап |
|---|---|---|
| `ServerScriptService.Events.EventHandler` | `require` модуля `MoonNight`; функция `MoonNightEvent(duration)` (таймер, удача Secret ×1.5, Start/Stop); запись `MoonNight = MoonNightEvent` в `EventHandlers` | `EventHandler_beforeMoonNight_20261211` |
| `ServerScriptService.Spawning.SpawnService` | Перед `spawnRandomMythic` добавлен обработчик `ServerStorage.SpawnBrainrotNamed` → `spawnBrainrotByName(name)` (мем выходит из портала `RoadSpawns.1`) | `SpawnService_beforeMoonNight_20261211` |
| `ReplicatedStorage.Configs.EventShopConfig` | Запись `MoonNight` («Jupiter Incident», Tier 3) перед `SpawnBoss` | — (одна вставка) |
| Cmdr: `BuiltInTypes.GameTypes`, `Admin.startevent`, `starteventServer`, `stopevent`, `stopeventServer` | `MoonNight` добавлен в списки ивентов | — |
| `ServerStorage.Items["Gravity Coil"].GravityCoilScript`, `["Green Balloon"].BalloonScript` | Сила считается от `workspace.Gravity × workspace:GetAttribute("CoilScale")` (было от константы 196.2), пересчёт при смене гравитации | `*_beforeMoonNight_20261211` |
| `ServerStorage.Items["Rainbow Coil"].RainbowCoil` | Множитель `CoilScale` | `Rainbow Coil_RainbowCoil_beforeMoonNight_20261211` |

### Важные детали для того, кто переносит
- **Прыжок.** У персонажей `UseJumpPower = false`, поэтому одна низкая гравитация прыжок не повышает. Клиент на время ивента ставит `JumpHeight × 196.2 / gravity` (7.2 → ~28) и потом возвращает.
- **Атрибут `workspace.CoilScale`** ставит ивент (0.3) и снимает в конце. Без атрибута пружины работают как раньше.
- **Ключи.** Путь каждого ключа сервер проверяет заранее за весь цикл (~130 с): не ближе 3.2 studs к стенам, крышам и земле и не выше 26 над землёй. Ключей в 1.5 раза больше цели.
- **Трава** перекрашивается только на клиенте: зелёные детали с тегом `ColorChangable` красятся палитрой (земля, деревья, кусты). Порталы мемов и лидерборды не трогаются.
- **Пушка** стреляет в `PortalA.VortexCenter.BeamTarget`; мем появляется через `RoadSpawns.1` (Tunnel2). Если в основной игре другие координаты туннелей или спавна, поправить позицию порталов и `Target` у пушки.
- **Map style:** все детали ивента используют MaterialVariant карты («2022 Stud», «2022 Small Stud», «2022 Inlet», «2022 Weld», «2022 Universal», на неоне «Stud [Flat]»). Эти варианты должны быть в `MaterialService` основной игры, иначе детали будут голым Glacier.
- **Ассеты Creator Store:** луна `9431798152`, Юпитер `907848163`, текстуры неба из `14828385099`, текстуры VFX (id в `MoonNightClient`, таблица `TEX`, и в `MoonFX`). Звуки в `Events.MoonNight.Sounds` в копии плейса не грузились (нет доступа): проверить в основной игре и при необходимости заменить.

### Как проверить после переноса
1. Play → консоль сервера: `startevent MoonNight` (или Event Shop).
2. Должны быть: ночь, порталы поднялись, туннели ушли вниз, 4 метеорита упали, ключи летают, табличка над пушкой «🔑 0 / N».
3. Собрать ключи: каждый ключ летит в пушку, на последнем заряд, катсцена, луч, из портала выходит мем, начинается новый раунд.
4. Прыжок заметно выше; с Gravity Coil выше, но не улетает.
5. `stopevent MoonNight`: всё вернулось (день, туннели, гравитация 196.2, прыжок 7.2, трава зелёная).

## Бэкапы (`ServerStorage.UIBackups`)
`GuiScripts_Optimize_20261210`, `ServerMotionScripts_20261210`, `BrainrotConfig_beforeHints_20261211`, `EventHandler_beforeMoonNight_20261211`, `SpawnService_beforeMoonNight_20261211`, `Gravity Coil_GravityCoilScript_beforeMoonNight_20261211`, `Green Balloon_BalloonScript_beforeMoonNight_20261211`, `Rainbow Coil_RainbowCoil_beforeMoonNight_20261211`, `Meteor_before_cracks_20261211`, `MoonNight_assets_before_ownerEdit_20261211`.
В основную игру их переносить не нужно, это история правок.

## Открытые вопросы
- Цена ивента в Event Shop: стоит Tier 3, владелец не подтверждал.
- Шанс CaseOh Planet ×3 во время ивента не сделан.
- Не проверено: несколько игроков, телефон, звуки на живом плейсе.
