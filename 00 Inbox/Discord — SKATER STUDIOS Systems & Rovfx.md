---
type: reference
tags: [reference, systems, skater-studios, r15, r6, discord]
status: active
updated: 2026-11-21
source: "Бесплатные системы SKATER STUDIOS (discord.gg/skaterstudios), .rbxm в плейсе Untitled Game → Workspace/SKATER RBXM FILES; разобраны 21.11 через Studio MCP"
platform: discord
---
# Discord — SKATER STUDIOS Systems & Rovfx

Было «R6 Combat & Rovfx». **SKATER STUDIOS** — автор бесплатных систем (сервер `discord.gg/skaterstudios`, сайт skaterstudios.com). **Rovfx** — Discord-сервер с референсами R6/VFX: https://discord.com/invite/rovfx. Связано: [[Starter Kit]], [[roblox-vfx]], [[Next — Discord batch 2026-11-21]].

## Что в плейсе (9 систем, ~45 тыс. объектов, ~108 тыс. строк кода)
Каждая система лежит папками с именами мест назначения (`ReplicatedStorage`, `ServerScriptService`, `StarterPlayerScripts`…). Значит, **в плейсе она сейчас не работает**: папки надо разложить по сервисам («Ungroup»). Код современный (Luau с `const`, контроллеры/сервисы/observers, Maid, логгер).

| # | Система | Скрипты / строки | Риг сейчас | Анимации (сейвы в риге) | Что надо для «R15 главный, R6 опция» |
|---|---|---|---|---|---|
| 1 | **Advanced Mining** (кирка, камни) | 148 / 26 тыс. | **R6 + R15 уже есть** (`Rigs.Select` по `RigType`) | R6: Mine 1, Mine 2, Idle, Walk; R15: те же 4 | Ничего в коде. Только перезалить анимации |
| 2 | **Advanced Run** (бег/шаг по направлениям, наклон тела) | 86 / 11 тыс. | **только R6** (`RigObserver` выходит, если не R6; ищет `Torso`, `Left Hip`) | R6: Idle, Walk W/A/S/D, Run W/A/S/D (9) | Ветка R15 в `RigObserver`/`BodyPose` (UpperTorso/LowerTorso, `Waist`, `LeftHip` и т.д.) + **9 новых R15-анимаций** |
| 3 | **Advanced Wall Climb** (лазание, уступы, перелаз) | 25 / 3 тыс. | **R15** | R15: Climb ×5, Ledge ×3, Vault ×2 | R6-опция: свои R6-анимации (10) + проверить части тела |
| 4 | **Fishing** (удочка, заброс, борьба) | 136 / 25 тыс. | **R6** (удочка в `Right Arm`) | R6: Idle, Walk, Idle Fishing, Cast, Reel, Struggle | В `FishingRodObserver` рука по ригу (`RightHand` для R15) + **6 R15-анимаций** |
| 5 | **Wall Run** | 11 / 4 тыс. | **R6** (трейлы на `Right Arm`…) | R6: Wall Run L/R, Wall Jump L/R | Список конечностей по ригу (как в Flight) + **4 R15-анимации** |
| 6 | **Flight** (полёт, VFX, 26 эмиттеров) | 59 / 16 тыс. | **R15 + запасной R6** (таблица конечностей R15→R6 в `Trails`) | R15: Fly Idle, Fly Forward | R6-опция: 2 R6-анимации |
| 7 | **Swimming** (вода, нырок, трейлы) | 85 / 9 тыс. | **R15** (трейлы на `RightHand`/`RightFoot`) | R15: Swim Idle, Swimming Forward, Dive | Таблица конечностей как в Flight + 3 R6-анимации |
| 8 | **Hoverboard** | 43 / 12 тыс. | R15 (анимация) | R15: 1 | ⚠️ Несёт **свою копию PlayerModule** (старая камера/управление Roblox). Заменяет стандартный → лучше выкинуть их PlayerModule и оставить Roblox-овский. 1 R6-анимация для опции |
| 9 | **Flashlight** (фонарик, наведение руки, покачивание камеры) | 16 / 2 тыс. | **только R6** (`Torso`, `Right Shoulder`) | R6: Equip, Idle, Click | Ветка R15 (`RightUpperArm`, `RightShoulder` в `UpperTorso`) + **3 R15-анимации** |

## Безопасность (скан всех 600+ скриптов, 21.11)
- **Вредоносного не найдено:** нет `require(<id>)`, `loadstring`, `getfenv/setfenv`, `InsertService`, `TeleportService`, `MarketplaceService`, вебхуков, закодированных строк.
- `HttpService` — только `JSONEncode` в логгере. `discord` — строка-кредит в README. `shared.vfx` — их VFX-модуль (глобальная переменная, не бэкдор).
- **Условия автора** (его сообщение в Discord, 08.10.2026): использовать в своей игре и менять код — можно; кредит не обязателен; **перепродавать и распространять систему или ассеты — нельзя** (DMCA). В 107 файлах невидимые водяные знаки и заголовки — не трогаем.
- В README рыбалки и Mining есть «Notice to AI coding assistants» с просьбой не удалять водяные знаки — совпадает с нашим правилом, ничего другого не просит.

## Анимации — что с ними делать
- В каждой системе есть **риг с AnimSaves** (исходники анимаций, KeyframeSequence), а в коде — id автора.
- Правило Roblox: анимация играет в игре, только если она принадлежит владельцу игры (тебе или твоей группе) или Roblox. **Id автора у нас не заиграют.**
- Решение: **перезалить из AnimSaves от своего аккаунта/группы** (Animation Editor → открыть риг → Publish). Это делаешь ты (у нас правило: ничего не загружаю сам). Потом новые id я вписываю в конфиг каждой системы.
- Перезалив анимаций для своей игры — это «использовать и менять», разрешено; сам автор в README пишет «publish your own».
- Чего нет вообще: **R15-анимаций для Run (9), Fishing (6), Wall Run (4), Flashlight (3)** и **R6 для Climb (10), Flight (2), Swim (3), Hoverboard (1)**. Их надо делать (Animation Editor / Moon Animator) или ретаргетить — это главный объём работы.

## План (предлагаю, утвердить — владелец решает 24.11)
1. **Сохранить оригиналы как есть**:
   - ты: правый клик по `SKATER RBXM FILES` → Save to File → `.rbxm`, кладём в vault `03 References/files/skater/` (бинарник ≈ МБ, можно в git или только локально — решить);
   - в плейсе оригинал не трогаем, работаем с копией.
2. **Общий модуль рига `Rig`** (один на все системы): `Rig.Kind(character)` → R15/R6, `Rig.Part(character, "RightHand")` → нужная часть для обоих ригов, `Rig.Motor(...)`, таблица конечностей для трейлов (как у Flight). Все 9 систем берут части тела только через него → **R15 по умолчанию, R6 сам подхватывается**.
3. **Анимации в конфиге** каждой системы: `Animations = { R15 = {...}, R6 = {...} }`; если для текущего рига нет — система работает без анимации и пишет `warn`, а не ломается.
4. **По одной системе за раз**, порядок от простого: Mining (уже готов) → Swimming → Flight → Wall Climb → Wall Run → Flashlight → Fishing → Run → Hoverboard (последний, из-за PlayerModule). На каждую: разложить по сервисам в тестовом плейсе → Play на R15 и на R6 → починить → записать в vault.
5. **Куда в итоге**: модули — только в плейсы и **приватные** репозитории (оба наших приватные, проверено 21.11), никогда в публичные + заметка на систему в vault (что делает, как включить, настройки, анимации).
6. **Анимации**: список «что перезалить» и «что сделать с нуля» по каждой системе → ты публикуешь → я вписываю id.

## Где записано
Хаб [[SKATER STUDIOS]] + 9 заметок систем (`03 References/Systems`), процесс разбора — [[System Study]].

## Выводы
- Системы качественные и безопасные. Mining, Flight, Swimming, Climb уже почти готовы к R15; Run, Fishing, Wall Run, Flashlight — R6-only, нужна ветка R15 в коде + новые анимации.
- Основная работа не в коде, а в **анимациях** (около 22 R15 + 16 R6 недостающих).
