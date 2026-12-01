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
- **Ждём владельца:** скопировать в Ragdoll Sledding `ReplicatedStorage.Assets`, `SoundService.Sounds`, `Workspace.Animations` из плейса рукопашки (копировать через Claude дорого: 51 КБ+).
- Дальше: код в кит (`Kit/CombatConfig`, `Services/Combat` + `Damage` + `Ragdoll` R15, клиент `Modules/Combat` + `CombatCamera`, кнопки телефона) → манекены R15 → тест → анимации 3-го лица в Blender → видео владельцу.

## Правила, которые нарушал (не повторять)
- Перед новой системой **сначала искать готовую** (`03 References/Systems`, игры владельца, паки) — память `reuse-ready-systems-first`.
- Не ставить Monitor-счётчики на долгие задачи (лимит).
