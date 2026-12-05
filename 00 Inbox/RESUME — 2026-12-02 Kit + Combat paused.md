---
type: resume
tags: [resume, starter-kit, combat, rounds, animation]
status: active
updated: 2026-12-02
---
# RESUME 2.12 — кит, бой на паузе (читать первым после компакта)

Сначала `git pull` в studio-brain, rstudio-skills, r-projects (vault: ветка `codex/new` → `git push origin HEAD:main`). Скиллы копировать в `~/.claude/skills`. Старые RESUME удалены 2.12 (владелец), лежат в git-истории; живое из них перенесено вниз.

## Вердикт владельца 2.12
«Анимации хуево выходят, комбат ублюдский» — **бой и анимации на паузе**. Не продолжать без команды владельца. Что сделано — остаётся в ките и плейсе как есть (не удалять).

## Роль и курс
- Владелец 1.12: я **скриптер**, фокус — стартовый кит и системы ([[Gamedev Goals]], [[Systems Roadmap]]). Художка (UI-нарезка, Blender-модели, анимации) — на паузе.
- **Перед любой новой системой сначала искать готовую** (`03 References/Systems` — 13 систем SKATER, игры владельца, паки) — память `reuse-ready-systems-first`.

## Кит (`rstudio-skills/roblox-starter-kit`) — что есть и проверено
Сохранения, валюты, магазин, Robux, ежедневка, подарки, коды, колесо, лидерборды, инвентарь, квесты (окно CTA), соц-награды (проверены 1.12), админ-панель на Iris (проверена 1.12; Iris владелец вставил в `ReplicatedStorage.Modules.Iris`), **раунды** (своя система, проверены 1 и 3 игрока, [[Rounds System Plan]]), **рукопашка SKATER на R15** (код проверен 2.12, см. ниже), HUD-кнопки `Config.HudButtons`, Rig R15/R6.

## Тестовый плейс = Ragdoll Sledding (71929033659605)
- Санки/магазин/коды — в архиве `ServerStorage.Archive_RagdollSledding_2026-11-30`. Две тестовые арены `ServerStorage.Maps` (Arena, Pit).
- **Раунды выключены** в плейсе (`RoundsConfig.Enabled = false`) на время теста боя — включить, если вернёмся к раундам.
- Бой: `ReplicatedStorage.CombatAssets` (ассеты SKATER + `Keyframes`), исходник SKATER `ServerStorage.SkaterSource`, R6-ключи `ServerStorage.SkaterAnimations`, инструмент `ServerStorage.RetargetR6R15`, R15-риг `ServerStorage.R15RetargetRig`, 3 манекена у спавна `workspace.CombatTest`.
- Studio MCP: локальный сервер = каждое окно свой studio_id (сервер datamodel "Server", игроки "Client"). Если окно Studio не на экране — снимки чёрные/таймаут.

## Бой (пауза) — где что
- План боя удалён владельцем 5.12 (бой убран из плана). Код в ките: `Kit/CombatConfig`, `Services/Combat` (+`Damage`, `Ragdoll`), `Modules/Combat`, `Modules/CombatCamera`. Проверено: удар 13, блок спереди/сзади, атакующий манекен, смерть → рэгдолл → респавн, VFX; руки 1-го лица — отдельная модель у камеры (баг SKATER исправлен).
- Анимации 3-го лица R15 v1 (перенос по направлениям) — владельцу **не понравились**. Инструмент `roblox-animation/scripts/retarget_r6_r15.luau`, стиль SKATER `roblox-animation/references/skater-fight-style.md`, видео `03 References/files/animations/out/Fist_*`. Пистолет не начат.
- Анимации для живой игры никогда не публиковались (временные id работают только в Studio).

## Что ещё в работе / на выбор владельцу
- Список дел 1.12 ([[Gamedev Priorities]]): UI из нарезки картинок (референсы Brickpop/Candybox отправлены, ждём листы от владельца — [[Image UI Test (2026-12-01)]]), промпт-инжиниринг, TikTok — частично отложены после решения «я скриптер».
- Системы по [[Systems Roadmap]]: NPC/враги, питомцы, трейды, строительство, локализация, live-ops, бустеры, ребёрт.
- Скилл LihFolk voxel установлен: [[lihfolk-stud-voxel — review 2026-12-01]].

## Правила, которые нарушал
- Готовые системы первыми (SKATER) — не писать с нуля.
- Не ставить Monitor-счётчики на долгие задачи (лимит).
- Не показывать владельцу непроверенное как готовое; по видео, а не по числам.

## Перенесено из старых RESUME (26.11–1.12, удалены 2.12)
- **Плейс:** Ragdoll Sledding placeId 71929033659605, universe 10779138639, группа HyperVisor Studio 720565054 (меши этой игры можно грузить от неё). Код игры санок в архиве плейса; кит: DataStore `RagdollSledding_v1`.
- **Анимации (правила владельца 30.11):** тяжесть, рывки, дрожь — только зомби и подобным; обычный игрок двигается чисто. Проверять по видео и кадрам подряд, перед показом — график `spacing_chart`. Всё в 60 fps. Импорт FBX в Studio так и не проверен ❓. Детали: [[Animation Pipeline]], `roblox-animation/references/lessons.md`.
- **Blender:** только Codex через `rstudio-skills/claude-setup/codex/run-codex-blender.ps1`, по одному прогону и только по команде владельца. Санки круг 3 — `03 References/files/ragdoll-sledding/sleds_r3/`.
- **Инвентарь v2:** проверен в Play 29.11 и перенесён в кит.
- **Стиль кода владельца:** без комментариев, `warn` на ошибки, файл целиком.
- **Хвосты:** SKATER — код IK ещё в плейсе Untitled Game (убрать); CTA — тест на 2+ игроков и публикация (владелец), баг #5 ждёт ID из Error Report.
