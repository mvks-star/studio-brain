---
type: reference
tags: [reference, systems, skater-studios, weapons, fps]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS «First-Person Gun System», плейс 03 References/files/skater/First-Person Gun System.rbxl; разбор 21.11 через Studio MCP"
---
# SKATER — First-Person Gun

Оружие от первого лица: вьюмодель с руками, прицеливание, стрельба, отдача, перезарядка, патроны, хитбоксы, урон, **рэгдолл** при смерти, тряска камеры, наклоны тела, тир с мишенями и счётчиком. Один пистолет (Glock-19). **Только R6** (подробно ниже). 39 скриптов / 6.4 тыс. строк. Хаб: [[SKATER STUDIOS]].

## Файлы и условия
- Оригинал: `03 References/files/skater/First-Person Gun System.rbxl` (0.4 МБ). **Только приватно.**
- В файлах нет заголовков, водяных знаков и кредитов. Считаем, что действуют общие условия SKATER (использовать и менять можно, распространять нельзя) ❓.
- Безопасность: 39 скриптов проверены, опасного нет.

## Как устроена
- `ReplicatedStorage.Modules.Services`: `Loader` (все сервисы в одной таблице), `Animations`, `Hitbox`, `FXUtilities`, `Sound`, `Packets`, `Util`, `CameraShake`.
- `ReplicatedStorage.Modules.Gameplay`: `WeaponController` (клиент: вьюмодель, стрельба, прицел), `WeaponConfig`, `InputController`, `RagdollData`, `FiringRangeController`.
- `ReplicatedStorage.Assets`: анимации FirstPerson / ThirdPerson, модели (`Weapons/Glock-19`, `Bullet`, `Target`, `ViewportTemp`), VFX попаданий.
- Сервер: `ServerScriptService` — `Server`, `OnJoin`, `Targets`; `ServerStorage.Modules` — `WeaponManager`, `DamageManager`, `Libs/Ragdoll`.
- Персонаж: `StarterCharacterScripts` — `Tilting` (наклоны), `Camera`, своё `Animate` (R6), `Character`, `FiringRange`. GUI: `Keybinds`, `WeaponHUD` (`AmmoDisplay`), `FiringRange`.

## Настройка оружия (`WeaponConfig`)
```
Glock = { Damage = 14, Recoil = 3, MaxAmmoInMag = 15, StartingAmmo = 999, ShootCooldown = 0.25, ReloadTime = 1.25, Range = 700 }
```
Новое оружие = новая запись + модель в `Assets/Models/Weapons` + анимации.

## Чему учимся
- **Оружие — таблица в конфиге**, логика общая (как «паспорт» у машин, см. [[SKATER — Car Driving]]).
- **Вьюмодель = «поддельные» руки персонажа** («Fake Left/Right Arm») + свои FP-анимации, отдельно от анимаций для других игроков (TP). Так в FPS делают руки в кадре.
- **Урон на сервере** (`DamageManager`), хитбоксы отдельным сервисом, рэгдолл как отдельная библиотека с данными суставов (`RagdollData`).
- **Сочность**: отдача, `CameraShake`, наклоны тела (`Tilting`), VFX попаданий, звук смены плеча (`ShoulderSwap`).
- **Тир с мишенями по тегу** `Target` — готовое место проверки ощущения стрельбы.

## R6 / R15
- **R6 — работает** (Play 21.11: ошибок скриптов нет, только анимации автора).
- **R15 — не работает**: зависают `Animate` и `Tilting` (ждут `Torso`). Привязка к R6 в 10 скриптах (37 мест): руки вьюмодели `Right/Left Arm`, своё R6-`Animate`, суставы рэгдолла, хитбокс на `Right Arm`, приварка пистолета к `Right Arm`, наклоны через R6-суставы.
- **Перевод на R15 — это отдельный проект**, а не пара строк:
  - вьюмодель с R15-руками;
  - новые FP- и TP-анимации (15 шт.);
  - R15-рэгдолл (`RagdollData` под 15 частей);
  - стандартный `Animate` вместо их R6-версии;
  - правки `Tilting`, `Hitbox`, `Server`, `OnJoin`, `WeaponController`.
- Для FPS-игр R6 — частый выбор. Вариант: оставить систему «только R6» (игра с ней ставит аватар R6).

## Ассеты
- **Анимации (15) — перезалить** (автора, у нас не играют). Исходники — `Workspace.Animations` (First/Third Person) и `ServerStorage.RBX_ANIMSAVES`. Куда вписать: `ReplicatedStorage.Assets.Animations`.
  - FirstPerson: Idle `133116441422884`, Run `86171087407462`, Shoot `101300795583793`, Aim `71622016132495`, Aim Idle `100693789912988`, Aim Shoot `117077547988657`, Reload `106749835036041`.
  - ThirdPerson: Idle `77565829426729`, Run `99815515037178`, Shoot `97423801770500`, Aim `108329741262762`, Aim Idle `105102771977042`, Reload `97416271403356`, Hit1 `113399301159666`, Hit2 `121964160711253`.
- Звуки (работают): Shoot `140155471173433`, Aim `130272766865106`, Reload `118488201888981`, ShoulderSwap `91345112515979`, Death `140099102432249`, Blood `136639519347562`, Target `2039907664`, Error `90321528664115`.

## Статус
Сохранена как есть, работает на R6. R15 — по решению владельца (отдельный проект).
