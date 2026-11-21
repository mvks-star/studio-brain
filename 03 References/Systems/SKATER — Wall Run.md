---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Wall Run
Бег по стене и прыжок от стены, трейлы на конечностях. **R6.** 11 скриптов / 4 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Как устроена
`Wallrun` (StarterCharacterScripts) → Animations, Modules, Packages: **Shake, Spring, PID**, Trove, Signal, Log. Конфиг: `TrailLimbs`.

## Чему учимся
- **PID-регулятор** держит у стены, **Spring** — плавные наклоны/камера ❓. «Физическое» ощущение без физики Roblox.
- Тряска камеры (`Shake`) на прыжке.
- Трейлы на списке конечностей из конфига.

## R15
`TrailLimbs` (`Right Arm`…) → через `Rig` (как в Flight). **Нужны 4 R15-анимации.**

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
