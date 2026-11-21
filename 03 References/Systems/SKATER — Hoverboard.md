---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Hoverboard
Ховерборд: включение, анимация, GUI-спрайты, звуки. **R15.** 43 скрипта / 12 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Как устроена
ReplicatedStorage: модель `Hoverboard`, Remote `Toggle`, `Sprites`, `Flash`. StarterPack: `Client` → `Server`. StarterGui: `ScreenGui`, `Sprites`. ⚠️ StarterPlayerScripts: **своя копия PlayerModule** (камера/управление Roblox) с правкой камеры для доски (`isOnASkateboard`).

## Чему учимся
- Камера «как в машине» для доски.
- GUI-спрайты/вспышка на действия.

## Риски
Своя копия PlayerModule заменяет стандартную и устаревает с обновлениями Roblox. План: выкинуть их PlayerModule, камеру сделать своим контроллером поверх стандартного. Делать последним.

## R6
1 R6-анимация.

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
