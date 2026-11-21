---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Swimming
Плавание в объёмах воды, нырок, дыхание, подводные эффекты. **R15.** 85 скриптов / 9 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Как устроена
Клиент (17): `SwimAnimator`, `SwimController`, `SwimPhysics`, `SwimInput`, камера (HeadFollow, Framing, FieldOfView, Shake, Underwater, Vignette), `SwimBubbles`, `UnderwaterMotes`, `UnderwaterAudio`, `SwimTrails`, `BreathGui`. Shared: `WaterVolumes`, `SwimState`, `BreathState`, конфиги. Сервер: `SwimSystem`, `SwimCollision`. Вода по тегу `Water`.

## Чему учимся
- **Вода = любая часть с тегом**, а не Terrain — работает в любой карте.
- **Камера под водой из маленьких модулей** (FOV, виньетка, тряска, следование за головой) — каждый эффект отдельно.
- **Атмосфера**: пузыри, частицы, приглушённый звук под водой.
- Дыхание отдельным состоянием + GUI.

## R6
Таблица конечностей для трейлов (как в Flight) + 3 R6-анимации.

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
