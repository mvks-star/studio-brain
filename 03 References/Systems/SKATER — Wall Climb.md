---
type: reference
tags: [reference, systems, skater-studios]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS, плейс Untitled Game → Workspace/SKATER RBXM FILES; разбор 21.11 (структура + ключевые строки; ❓ = вывод по названиям модулей)"
---
# SKATER — Wall Climb
Лазание по стенам, уступы, перелаз. **R15.** 25 скриптов / 3 тыс. строк, один LocalScript. Хаб: [[SKATER STUDIOS]].

## Как устроена
`Climbing` (StarterPlayerScripts) → Controllers: `ClimbController`, `LedgeController`, `CameraController`; Shared: `Configuration` (Keybinds, Climb, Ledge, Camera), `Blockers`, `WallAttachment`, `Sequencer`, `InputActions`.

## Чему учимся
- **Всё на клиенте** — паркур без задержки сети.
- **Блокеры** (`Blockers`): где лазать нельзя ❓.
- **Прикрепление к стене** + секвенсор: лезть → уступ → перелаз.
- Конфиг по разделам (клавиши / лазание / уступ / камера).

## R6
Сделать 10 R6-анимаций (Climb ×5, Ledge ×3, Vault ×2), проверить части тела.

## Статус 21.11
Установлена, код R15 + R6 работает без ошибок (Play). Правки: [[SKATER — Changes]]. Ждёт анимаций.
