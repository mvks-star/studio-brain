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
