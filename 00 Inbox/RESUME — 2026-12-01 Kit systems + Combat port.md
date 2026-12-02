---
type: resume
tags: [resume, starter-kit, combat, rounds]
status: active
updated: 2026-12-01
---
# RESUME 1.12 — системы кита и перенос боя SKATER (читать первым после компакта)

`git pull` в studio-brain, rstudio-skills, r-projects. Кит: `rstudio-skills/roblox-starter-kit` (копия в `~/.claude/skills`). Тестовый плейс кита = **Ragdoll Sledding** (санки в архиве `ServerStorage.Archive_RagdollSledding_2026-11-30`).

## Сделано 30.11–1.12 (всё в ките и плейсе, запушено)
- Соц-награды, админ-панель на Iris (Iris вставлен владельцем в `ReplicatedStorage.Modules.Iris`), квесты CTA-окно, HUD-кнопки `Config.HudButtons`.
- **Раунды** (своя система, CTA не берём): [[Rounds System Plan]] — проверено 1 и 3 игрока (локальный сервер Studio: каждое окно — свой studio_id; сервер = datamodel "Server", игроки = "Client").
- Скилл LihFolk voxel установлен (`~/.claude/skills/stud-voxel-creatures`, Pillow в `vendor`, Python Blender): [[lihfolk-stud-voxel — review 2026-12-01]].
- Владелец 1.12: роль = **скриптер**, фокус на ките и системах ([[Gamedev Goals]]). UI-нарезка, exploded Blender и т. п. — на паузе.

## Сейчас: перенос рукопашки SKATER в кит на R15
План и всё прочитанное: [[Combat Port Plan (SKATER)]]. Решения владельца: R15; анимации делает Claude в Blender и сам ставит в Studio; **владелец смотрит все анимации до публикации**; пистолет потом; камера 1-е лицо.
- Код SKATER прочитан целиком (оба .rbxl открыты в Studio: `03 References/files/skater/`).
- Анимации 1-го лица (5) не зависят от R15 — берём как есть; на R15 делаем 5 от 3-го лица (Punch1/2, Block, Hit1/2) по R6-ключам автора (`workspace.Animations.Third-Person Animations.AnimSaves`).
- 2.12: ассеты скопированы (лежат в `ReplicatedStorage.CombatAssets`, исходник SKATER в `ServerStorage.SkaterSource`, R6-ключи в `ServerStorage.SkaterAnimations`).
- 2.12: **код рукопашки перенесён в кит и проверен** (кит `89d6e3c`): удар 13, блок спереди/сзади, атакующий манекен, смерть → рэгдолл → респавн, VFX. Руки 1-го лица — отдельная модель у камеры (баг SKATER исправлен). 3 манекена у спавна (`workspace.CombatTest`), раунды в тестовом плейсе выключены (`RoundsConfig.Enabled = false`).
- Стиль SKATER записан в скилл: `roblox-animation/references/skater-fight-style.md`.
- 2.12: **5 клипов 3-го лица перенесены на R15 v1** инструментом `roblox-animation/scripts/retarget_r6_r15.luau` (в плейсе: `ServerStorage.RetargetR6R15`, результат `ReplicatedStorage.CombatAssets.Keyframes.ThirdPerson`, сервер и клиент в Studio регистрируют их сами). Видео сравнения v1: `03 References/files/animations/out/Fist_Punch*_R15_v1_*`. Боковой вид в рендере перекрывается (сдвиг ригов по X) — исправить; по кадрам в игре не проверено (окно Studio было свёрнуто → чёрные снимки).
- **Дальше:** правки v1 по замечаниям владельца + проверка в игре (манекены), Hit1/Hit2/Block рендер, потом владелец смотрит всё и публикует.

## Правила, которые нарушал (не повторять)
- Перед новой системой **сначала искать готовую** (`03 References/Systems`, игры владельца, паки) — память `reuse-ready-systems-first`.
- Не ставить Monitor-счётчики на долгие задачи (лимит).
