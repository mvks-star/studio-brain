---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Run
Ходьба/бег с отдельными анимациями на W/A/S/D, наклон и поворот тела к камере, шаги, выносливость. **Только R6.** 86 скриптов / 11 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Как устроена
Shared: `Run`, `BodyPose`, `Stamina`, `Footsteps`, `CameraMotion`, `Packets`, `Interface`, `DisableFeatures`. Клиент: ввод, камера, бег, поза, шаги, интерфейс. Сервер: `PoseService` (поза видна другим ❓). `RigObserver` выходит с warn, если риг не R6.

## Чему учимся
- **8 направлений анимаций** (Walk/Run × W/A/S/D) вместо одной — движение выглядит «дорого».
- **Поза тела по камере**: часть поворота в торс (`TorsoYawShare`), часть в голову.
- **Поза передаётся через сервис** — другие игроки видят наклоны ❓.
- Выносливость + шаги + движение камеры при беге.

## R15
`RigObserver` (Torso, Left/Right Hip, Left/Right Leg) и `BodyPose` переписать через `Rig` (UpperTorso/LowerTorso, `Waist`, `LeftHip`/`RightHip`). **Нужны 9 R15-анимаций.**

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
