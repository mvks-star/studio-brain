---
type: reference
tags: [reference, systems, skater-studios, vehicles]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS «Advanced Car System», плейс 03 References/files/skater/Advanced Car Driving System.rbxl; разбор 21.11 через Studio MCP"
---
# SKATER — Car Driving ⭐

Владелец: «мастхев, плавная и крутая». Машины для любых игр: клавиатура, геймпад и телефон, пассажиры, двери с подсказками, респавн, HUD-спидометр, буст, фары, дрифт, переворот. **Риг не важен**: код не обращается к частям тела, проверено в Play на R15 и на R6 (сел за руль, ошибок 0). 86 скриптов / 13 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Файлы
- Оригинал: `03 References/files/skater/Advanced Car Driving System.rbxl` (1.3 МБ). Весь плейс с картой и 5 машинами. **Только приватно.**
- Условия автора в README: кредит не обязателен, **перепродавать и распространять нельзя**. Водяные знаки не трогаем.
- Безопасность: 86 скриптов проверены. Нет `require(id)`, `loadstring`, `getfenv`, HTTP-запросов, телепортов, покупок.

## Как устроена
- `ReplicatedStorage.CarSystem`:
  - `Configuration` — общие настройки (камера, HUD, респавн, звуки);
  - `Rules/` — 11 правил: Suspension, Tire, Steering, Drivetrain, Seating, Respawn, Gauge, CameraView, TireEffects, Boost, BodyMotion;
  - `Vehicle` — физика и анимация одной машины;
  - `Cars/` — по одному короткому файлу на машину + `Styles` (как едет тип машины) + `Build`;
  - `Packets` (SwiftPacket);
  - `Packages`: Observers, Signal, Vide, SwiftPacket.
- `ServerScriptService.CarServer.Main` — сиденья, подсказки у дверей, респавн.
- `StarterPlayerScripts.CarClient`:
  - контроллеры Driver, Camera, Effects;
  - UI: Prompt, Dashboard, TouchControls, PassengerControls, Kit;
  - `Session`, `Device`.
- `ServerStorage.CarTools.RigCar` — инструмент **только для Studio**: из любой модели машины (в том числе A-Chassis) делает рабочую.
- Машина = модель с тегом `Car` в `Workspace.Cars`.

## Как добавить машину (из README автора)
1. Модель в `Workspace.Cars`. Внутри модель `Wheels` с колёсами `FL`, `FR`, `RL`, `RR` (лево/право — от водителя).
2. Command Bar: `print(require(game.ServerStorage.CarTools.RigCar).Rig(workspace.Cars["My Car"], { Config = "MyCar" }))`. Удаляет старые скрипты/GUI/звуки, строит риг, печатает значения (Ctrl+Z отменяет). Если не находит деталь — передать `SteeringWheel`, `BrakeLights`, `DriverSeat`, `Wheels`, `FixedParts`.
3. В `Cars` скопировать любую машину (кроме `Build` и `Styles`) → `MyCar`, задать `Name`, `Style`, `Weight`, вставить напечатанные значения.
4. Добавить в список `Cars`: `MyCar = require "@self/MyCar",`.
- Тюнинг: каждая машина — «паспорт» `Build.Car({ Name, Style, Weight, Acceleration, TopSpeed, Grip, Turning, Body… })`, значения — множители от стиля.

## Управление
| Действие | Клавиатура | Геймпад | Телефон |
|---|---|---|---|
| Газ / тормоз | W, S | RT, LT | gas, brake |
| Руль | A, D | левый стик | <, > |
| Ручник (дрифт) | Space | A | drift |
| Буст | Left Shift | LB | boost |
| Фары | L | Y | lights |
| Перевернуть | R | X | flip |
| Камера | T | RB | camera |
| Назад (держать) | V | правый стик | back |
| Выйти | F | B | exit |

## Чему учимся (образец для наших систем)
- **«Паспорт» объекта + стили**: машина — пара строк множителей поверх стиля (Race, Drift…). Так же делать оружие (стиль «пистолет/дробовик» + паспорт ствола) и питомцев.
- **Инструмент для Studio** (`RigCar`): автоматически превращает чужую модель в рабочий объект и печатает нужные значения. Повторять для своих систем (оружие, двери, лифты).
- **Правила по файлам** (`Rules/`): подвеска, шины, руль, трансмиссия отдельно. Каждое ощущение крутится само по себе.
- **Ввод на трёх устройствах** с одной таблицей действий + отдельный UI для пассажиров.
- **Сервер владеет сиденьями и респавном**, клиент — физикой своей машины, камерой, эффектами.

## Ассеты
- **Анимаций нет** (сидение стандартное) → перезаливать нечего.
- Звуки (`Configuration` / `Cars.Build`): Skid `109487442763183`, Backfire `160248280`, двигатель по умолчанию `80317022777602`.
- Декали машин: `1252125527`, `289040701`, номерной знак `575391537`. Текстуры карты: `5889822044`, `6372755229`, `16510058099`.
- Меши машин и карты (268 уникальных) — внутри моделей, работают.

## ⚠️ Модели машин
- **McQueen** — персонаж Disney/Pixar («Тачки»), **Lamborghini** — бренд. В публичной игре их не использовать: риск жалобы на IP. Нужны свои или бесбрендовые модели. Сама система (код) — без ограничений.
- Police Car, Undercover, Drift Car — проверить происхождение моделей перед релизом ❓.

## Статус
Сохранена как есть, правок не нужно: работает на R15 и R6.
