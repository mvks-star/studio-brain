---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Flashlight
Фонарик: рука целится за камерой, покачивание камеры, щелчок. **R6.** 16 скриптов / 2 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Как устроена
StarterCharacterScripts: `ArmAiming`, `AssetIDs`, `Client`, `Configuration`, `Server`, `Util`, `CameraSway`. StarterPack: Tool `Flashlight`. Тег `Flashlight`.

## Чему учимся
- **Рука целится туда, куда смотрит камера** (`ArmAiming` через мотор плеча) — приём для любого оружия/инструмента.
- **Покачивание камеры** (`CameraSway`) — дёшево добавляет «вес».

## R15
`Client` ищет `Torso` и `Right Shoulder` → через `Rig` (`RightUpperArm`, `RightShoulder` в `UpperTorso`). **Нужны 3 R15-анимации** (Equip, Idle, Click).

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
