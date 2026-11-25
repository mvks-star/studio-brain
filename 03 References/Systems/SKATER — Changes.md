---
type: reference
tags: [reference, systems, skater-studios, changelog]
status: active
updated: 2026-11-21
source: "Наши правки систем SKATER STUDIOS в плейсе Untitled Game, 21.11; проверено в Play на R6 и R15"
---
# SKATER — наши изменения (R15 по умолчанию, R6 опция)

Все id ассетов: [[SKATER — Asset IDs]]. Оригиналы: `03 References/files/skater`.

Хаб: [[SKATER STUDIOS]]. Заголовки и водяные знаки автора не тронуты. Правки минимальные. Их можно повторить на свежей копии системы по этому списку.

## ▶️ ЗАДАЧИ НА 26.11 (решение владельца 25.11 вечером)
IK-заглушка — **плохая идея, отказались**. Делаем по-нормальному:
1. **Владелец:** переключить плейс обратно на **R6** (Game Settings → Avatar → R6) и вставить недостающие **Mining, Wall Climb, Fishing** (`03 References/files/skater/`).
2. **Claude:** убрать эксперимент с IK — модуль `ReplicatedStorage.RigIK`, ветку `ArmIK` во Flashlight `_Client` (+ `IKReach` в его конфиге), `FootIK` в `StarterPack.Client.Server` ховерборда. Вернуть хват фонарика R6 из атрибута `GripR6` на `StarterPack.Flashlight`. Оставить: `Rig` (+`Rig.CanPlay`), выключенные спрайты ховерборда, фикс `FX` полёта.
3. **Claude:** починить **все 9 систем до единой на R6** — каждую проверить в Play по-настоящему (геймплей, не только «нет ошибок»).
4. **Владелец:** опубликовать анимации из `AnimSaves` каждой системы (список и где менять id — [[SKATER — Asset IDs]]) → **Claude** вписывает новые id и проверяет, что играют.
5. **Найти R15-варианты** для анимаций, которые есть только под R6: Run (9), Fishing (6), Wall Run (4), Flashlight (3) — готовые бесплатные или сделать/ретаргетнуть; записать, где взяли.

## 25.11 вечер — эксперимент R15 + IK (отменён владельцем, см. задачи выше)
- Плейс переключён владельцем на R15. Сделано: `Rig.CanPlay(id)` (проверка через `ContentProvider`, работает на клиенте и сервере); Run подменяет стандартные анимации Animate только если авторские играют; Swim не глушит стандартные анимации без своих — **это оставить**.
- Ховерборд: эффекты на экране (`StarterGui.Sprites`, 19 мигающих картинок) выключены (`Enabled = false`), не удалены.
- Фонарик держался криво на R6: хват (`Grip`) рассчитан под анимацию автора, без неё фонарь торчит вниз. На R15 поставлен новый хват (старый в атрибуте `GripR6`).
- IK (`RigIK`, рука фонарика, ноги на ховерборде) работал технически, но владелец решил: плохая идея → убрать 26.11.
- Плейс сохранён (Team Create).

## 25.11 — переустановка + общий модуль `Rig` (R15 в приоритете, R6 запасной)
Плейс 21.11 не сохранялся → системы пропали. 25.11 владелец вставил `.rbxm` заново; установлено **6 из 9**: Run, Wall Run, Swimming, Flight, Flashlight, Hoverboard. **Mining, Wall Climb, Fishing не вставлены** — ждут владельца. Плейс сохранён (Team Create, версия 235).
- **`ReplicatedStorage.Rig`** — наш модуль (код без водяных знаков, он наш): `Rig.Kind(char)` → "R15"/"R6"; `Rig.Find(char, имя)` / `Rig.Wait(char, имя)` — принимает любое имя R6 или R15 («Right Arm», «RightHand», «Torso») и отдаёт нужную часть на текущем риге; `Rig.Motor(char, "RootJoint"|"Neck"|"Waist"|"RightShoulder"|"LeftShoulder"|"RightHip"|"LeftHip")`; `Rig.FindLimbs`. `warn` один раз, без поломки. Копии: `rstudio-skills/roblox-starter-kit/kit/ReplicatedStorage/Kit/Rig.luau` и `03 References/files/skater/modified/Rig.luau`.
- **Новые суставы Roblox (Avatar Joint Upgrade).** В этом плейсе R15-персонажи собраны на `AnimationConstraint`, а не `Motor6D`; запись `C0` в них — ошибка. `Rig.Motor` для них отдаёт обёртку: `C0`/`C1` читаются и пишутся в `Attachment0`/`Attachment1` (тот же смысл). Системы, которые крутят `C0` (поза Run, рука фонарика), работают без переписывания. Источник: [Avatar Joint Upgrade — devforum](https://devforum.roblox.com/t/avatar-joint-upgrade-for-physically-simulated-character-movement-is-now-live/4298561), [AnimationConstraint — docs](https://create.roblox.com/docs/reference/engine/classes/AnimationConstraint.md).
- Правки (заголовки и водяные знаки автора не тронуты):
  - Run `RigObserver` → `Resolve`: части и суставы через `Rig.Wait` / `Rig.Motor` (убран выход «только R6»).
  - Wall Run `Modules.Trails`, Swim `Client.SwimTrails`, Flight `Modules.Trails`: поиск конечности → `Rig.Find` (своих таблиц R6↔R15 больше нет, Flight оставил авторские алиасы как запасные).
  - Flashlight `_Client`: `WaitForChild("__Index")` перед require (гонка), плечо → `Rig.Motor(Character, "RightShoulder")`; на R15 смещение = исходное `C0`, базовый поворот 0.
  - Hoverboard: свой `PlayerModule` не ставим, GUI `ScreenGui` → `HoverboardGui`, клиент ждёт его через `WaitForChild`.
  - Flight: папка `FX` → `Model` с `ModelStreamingMode = Persistent`. Иначе при включённом стриминге шаблоны эффектов (стоят на высоте ~1300) не доходят до клиента → бесконечное ожидание `FloatVFX`.
- **Проверено Play 25.11** на R6 (аватар по умолчанию) и R15 (временный StarterCharacter на новых суставах): ошибок скриптов нет ни на сервере, ни на клиенте; все суставы и части находятся; трейлы строятся; фонарик экипируется; **ховерборд появляется по Q** на обоих ригах. Не проверено: геймплей с анимациями (id автора у нас не играют), вид позы бега/прицела глазами.
- Файлы 21.11 в `modified/` (кроме Hoverboard Client) **устарели** — актуальные версии в плейсе; повторить правки можно по этому списку.

## Установка (плейс Untitled Game, 21.11)
- Оригиналы: `ServerStorage._SKATER_ORIGINALS` (там скрипты не запускаются).
- Копии разложены по сервисам. Папки `TagList` слиты; модели из Workspace лежат в `Workspace.SKATER.<система>`.
- **Hoverboard:** их копия `PlayerModule` **не установлена**: она заменяет стандартное управление Roblox и устаревает. Без неё ховерборд работает на стандартной камере.
- `StarterPlayer.EnableMouseLockOption = false` (требование Mining).
- Тестовый `IceSlamClick` выключен (`Disabled`), чтобы клик не мешал кирке.

## Где лежат исправленные файлы
`03 References/files/skater/modified/` — полные исходники 6 изменённых скриптов (байт в байт как в Studio 21.11, сверено контрольной суммой; водяные знаки автора на месте). Чтобы собрать исправленную систему: взять оригинал `.rbxm` и заменить в нём эти скрипты.

## Правки в коде
| Система | Файл | Что изменено |
|---|---|---|
| Run | `ReplicatedStorage.RunSystem.Observers.RigObserver` → `Resolve` | Убран выход «только R6». Для R15: Torso = `UpperTorso`, ноги = `LeftFoot`/`RightFoot`, `RootJoint` = `LowerTorso.Root`, `Neck` = `Head.Neck`, `LeftHip`/`RightHip` в `Left/RightUpperLeg`. `BodyPose` менять не нужно: он крутит моторы в пространстве родителя, а оно у обоих ригов одинаковое |
| Fishing | `ServerScriptService.FishingSystem.Observers.FishingRodObserver` → `Attach` | R15: удочка на `RightHand`, `C0 = CFrame.new(0, 0.85, 0) * MotorOffset` (хват у кисти, а не в центре длинной R6-руки). Подгонка «на глаз» ❓, проверить, когда будут анимации |
| Wall Run | `StarterCharacterScripts.Wallrun.Modules.Trails` | Таблица `R15Limbs` (`Right Arm` → `RightHand`…): трейлы находят конечности на R15 |
| Swimming | `ReplicatedStorage.SwimSystem.Client.SwimTrails` | Обратная таблица `R6Limbs` (`RightHand` → `Right Arm`…): трейлы на R6 |
| Flashlight | `StarterCharacterScripts.skaterstudios.com Flashlight System.skaterstudios.com_Client` | (1) Баг гонки: `WaitForChild("__Index")` перед `require`. (2) R15-плечо: `RightUpperArm.RightShoulder`. (3) Смещение = исходное `C0` плеча R15, базовый поворот `0` (у R6 из конфига `1.55`) |
| Hoverboard | `StarterPack.Client` + `StarterGui` | Баг гонки + общее имя: GUI `ScreenGui` → `HoverboardGui`, `FindFirstChild` → `WaitForChild` |
| Mining, Flight, Wall Climb | — | Код не менялся: оба рига уже поддержаны (Mining: `Rigs.Select`; Flight: таблица R15→R6) или части тела не используются (Climb) |

## Проверено (Play, 21.11)
- R6 и R15 (R15 через `StarterCharacter`): все 9 систем загружаются **без ошибок скриптов**.
- Экипировка Flashlight, Fishing Rod (мотор на `Right Arm` / `RightHand`), Pickaxe, включение/выключение Hoverboard — без ошибок на обоих ригах.
- **Не проверено вживую:** сам геймплей (лазание, полёт, плавание в воде, бег по стене, копание камня, заброс) и внешний вид прицеливания фонарика на R15. Анимаций пока нет, а без них движение будет без поз.

## Анимации — что нужно от владельца
Все 34 анимации автора у нас не играют («asset must be owned by the place owner»).
1. Перезалить из AnimSaves каждой системы (Animation Editor → риг в `Workspace.SKATER.<система>` → Load → Publish) и вставить id в `Animations` системы. Делает владелец: сами мы ничего не загружаем.
2. У систем один набор анимаций под тип аватара игры (так у автора). Для игры на R15 нужны R15-версии, а их у автора нет для: **Run (9), Fishing (6), Wall Run (4), Flashlight (3)**. Для игры на R6 нет R6-версий: **Wall Climb (10), Flight (2), Swimming (3), Hoverboard (1)**. Их нужно сделать (Animation Editor / Moon Animator) или найти.
