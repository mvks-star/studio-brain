---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Fishing
Удочка, прицел, заброс, леска, поклёвка, борьба, улов. **R6.** 136 скриптов / 25 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Как устроена
Клиент: `AnimationController`, `AimController`, `FishingController`, `SoundController`, `CameraController`, `LineController`, `FishingRodObserver`. Shared: `Fishing`, `FishingFeel`, `FishPool`, `LineMotion`, `Motion`, `ForgeVFX`, `Network`. Сервер: `ToolService`, `CatchService`.

## Чему учимся
- **Отдельный модуль «ощущения»** (`FishingFeel`) — тайминги и отдача отделены от логики.
- **Леска как движение** (`LineMotion`, `LineController`) ❓.
- **Пул рыб** (`FishPool`); улов решает сервер (`CatchService`).
- Прицел заброса + камера во время борьбы.

## R15
`FishingRodObserver` крепит удочку к `Right Arm` → через `Rig` (`RightHand`). **Нужны 6 R15-анимаций.**

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
