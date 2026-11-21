---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Flight
Полёт с камерой, физикой и большим VFX (26 эмиттеров). **R15, R6 уже есть запасным.** 59 скриптов / 16 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Как устроена
`Flight` (StarterCharacterScripts) → Modules, Packages (Shake, Spring, Trove, Signal, Log), Screens, Scripts, FX. `Config`: Camera, Inputs, Physics, VFX. `ForgeVFX` — их VFX-слой. `Net` в ReplicatedStorage.

## Чему учимся
- **Таблица конечностей R15→R6** в `Trails` (`righthand → RightHand / Right Arm`) — образец для модуля `Rig`.
- **Конфиг Camera / Inputs / Physics / VFX** — ощущение крутится без кода.
- **ForgeVFX** — свой слой над частицами ❓, изучить для наших VFX ([[VFXmith]]).

## R6
2 R6-анимации (Fly Idle, Fly Forward).

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
