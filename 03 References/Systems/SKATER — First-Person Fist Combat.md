---
type: reference
tags: [reference, systems, skater-studios, combat, fps]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS «First-Person Fist Combat System», плейс 03 References/files/skater/First-Person Fist Combat System.rbxl; разбор 21.11 через Studio MCP"
---
# SKATER — First-Person Fist Combat

Рукопашный бой от первого лица: удары кулаками (комбо из двух ударов), блок, урон, рывок при ударе, отбрасывание, рэгдолл, тряска камеры, наклоны тела. Три манекена: обычный, атакующий, блокирующий. **Только R6.** 40 скриптов / 5 тыс. строк. Хаб: [[SKATER STUDIOS]].

**Тот же каркас, что у [[SKATER — First-Person Gun]]**: `Loader`, `Hitbox`, `CameraShake`, `FXUtilities`, `Sound`, `Packets`, `Ragdoll` + `RagdollData`, руки в кадре («Fake Arms»), `Tilting`, `Camera`, своё R6-`Animate`. Вдвоём они — **основа будущей боевой системы** (оружие + рукопашка на одном движке).

## Файлы и условия
- Оригинал: `03 References/files/skater/First-Person Fist Combat System.rbxl` (0.4 МБ). **Только приватно.**
- Заголовков, водяных знаков и кредитов в файлах нет. Считаем, что действуют общие условия SKATER ❓.
- Безопасность: 40 скриптов проверены, опасного нет.

## Как устроена
- `ReplicatedStorage.Modules.Services`: `Loader`, `Animations`, `Util`, `Hitbox`, `FXUtilities`, `CameraShake`, `Sound`, `Packets`, `Tidy` (очистка).
- `ReplicatedStorage.Modules.Gameplay`: `CombatController` (клиент), `InputController`, `CombatConfig`, `BasicStats`, `RagdollData`.
- Сервер: `ServerScriptService` — `OnJoin`, `Server`, `Collisons`; `ServerStorage.Modules` — `CombatManager`, `DamageManager`, `Libs/Ragdoll`.
- Управление: ЛКМ (держать — бить дальше), **F** — блок.

## Настройка (`CombatConfig`) — образец «боевого конфига»
- **Timings**: кулдаун удара 0.3, окно действия 0.3, окно урона 0.75, блок до 3 с.
- **RateLimits** (защита сервера): действие не чаще 0.06 с, урон — 0.03 с, звук — 0.05 с.
- **Security**: урон только на дистанции ≤ 18, белый список действий (`BasicAttack`, `BlockStart`, `BlockEnded`).
- **BasicAttack**: хитбокс 5×5×7 со сдвигом вперёд 2, 2 хитбокса, урон 13, эффект `BasicHit`, рывок 0.1 с на скорости 50.
- `BasicStats` — таблица атак по имени. Новая атака = запись в конфиге.

## Чему учимся
- **Защита в конфиге**: лимиты частоты, максимальная дистанция урона, белый список действий. Брать в любую нашу систему с Remote (и в [[Starter Kit]]).
- **Окна времени** (действие / урон / кулдаун) отдельно от анимации — так настраивается «вес» удара.
- **Один движок, разные режимы**: пистолет и кулаки — одна архитектура с разными конфигами и контроллерами.

## R6 / R15
- **R6 — работает** (Play 21.11: ошибок скриптов нет).
- **R15 — нет**: те же 27 мест, что у оружия (`Tilting`, `Animate`, руки в кадре, рэгдолл, `OnJoin`). Перевод на R15 — общий проект для обеих систем, общие правки делаются один раз.

## Ассеты
- **Анимации — перезалить** (автора). Исходники: `Workspace.Animations` и `ServerStorage.RBX_ANIMSAVES`; вписывать в `ReplicatedStorage.Assets.Animations`.
  - FirstPerson: Idle `71577765609715`, Run `92256791647668`, Punch1 `73819504170255`, Punch2 `117435404527129`, Block `84389228333915`.
  - ThirdPerson: Idle `73330505281062`, Run `102463397823886`, Punch1 `133279708103957`, Punch2 `111271765944493`, Block `125387491729568`, Hit1 `86315599407994`, Hit2 `101461100513723`.
  - Idle в `Animate`: `86099915730582` (автора). Остальное в `Animate` — стандартные анимации Roblox, работают.
- Звуки (работают): Punch `140192907374090`, Blood `140612589056574`, Blocked `113828106042161`.

## Статус
Сохранена как есть, работает на R6. R15 — вместе с оружием, по решению владельца.
