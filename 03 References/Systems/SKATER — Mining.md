---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Mining
Кирка у каждого игрока, камни с HP, добыча, дроп. **R6 + R15 уже поддержаны.** 148 скриптов / 26 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Как устроена
- Shared: `Configuration`, `MiningRules`, `RockRules`, `DropRules`, `Rigs`, `Features`, `Network`, `Sounds`, `ForgeVFX`, `HealthBar`, `CameraMotion`, `Vignette`, `WindPath`, `TouchInput`.
- Клиент (13 контроллеров): анимация кирки, ввод, shift-lock, разворот к камню, камера, эффекты камня, хват, виньетка, ветер, HP камня.
- Сервер: `PickaxeService`, `MiningService`, `DropService`. Observers: кирка, риг, камни.
- Пакеты: Signal, Maid, SwiftPacket (сеть), PerfectSequencer, Vide (UI), Observers.

## Чему учимся
- **Риг через таблицу настроек**: `Rigs.Select(Configuration.Rigs, Humanoid.RigType)` → для R15 рука `RightHand`, для R6 `Right Arm`. Эталон для нашего модуля `Rig`.
- **Камни по тегу** `Rock` + часть `Hitbox` — любую модель можно сделать камнем без кода.
- **Честный дроп**: награду получают все, кто нанёс ≥25 % HP камня; стаки «Gold Ore x3».
- **Мобильный ввод из коробки**: тап — один удар, удержание — копать дальше.
- **Отключаемые фичи** (`Features`, `HOWTODISABLEFEATURES`) — конфиг вместо правок кода.
- Сочность удара: движение камеры, виньетка, VFX камня ❓.

## Подключить
Разложить папки по сервисам → перезалить 4 анимации (Idle, Walk, Mine 1, Mine 2) под свой риг → камням тег `Rock` и `Hitbox` → снять `StarterPlayer.EnableMouseLockOption` → проверить звуки.

## Статус
Готов к R15/R6, нужен только перезалив анимаций.

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
