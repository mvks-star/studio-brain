---
type: resume
tags: [resume, ragdoll-sledding, session-handoff]
status: active
updated: 2026-11-26
---
# RESUME — читать первым после компакта / в новой сессии

Игра: [[Ragdoll Sledding]] (план + прогресс), промпты референсов: [[Ragdoll Sledding — Reference Prompts]].
Владелец: русскоязычный, отвечать по-русски, просто. Отчёт владельцу CTA (британец) — EN, дедлайн 28.11 (владелец CTA вернётся в пт 27.11 вечером); отчёт строим по этой тестовой игре.

## Где что лежит
- Плейс Studio: «Ragdoll Sledding! ❄️» placeId 71929033659605, universe 10779138639, группа **HyperVisor Studio 720565054** (меши грузить от неё, загрузка разрешена владельцем через Open Cloud; папка `D:\Studio\Exports\RagdollSledding\models...` одобрена в MCP Permissions). R15, API services вкл. Studio id меняется — `list_roblox_studios`.
- Кит установлен и настроен (DataStore `RagdollSledding_v1`, Data: Sled, Sleds, Upgrades, Best, TotalDistance, Runs, Rebirths, TestPasses; пассы = бесплатные заглушки). Игровой код: `ReplicatedStorage.Game.SledConfig`, `ServerScriptService.Game.SledService`, `StarterPlayerScripts.Game.SledController`, `ReplicatedStorage.Kit.Ragdoll`, `ReplicatedStorage.Kit.Rig`. Забег проверен в Play (140 studs → +140 монет).
- Карта: в мире только игровая геометрия (Map.Slope/Runout/Ramp/LandingField/UnderRamp, Lip, SledStarts). Всё, что собрано из Parts, — в `ServerStorage.MapBackups` (владелец: «уродство», карту делать мешами в Blender).
- Референсы 01–08: `D:\Studio\Exports\RagdollSledding\refs\` (+ vault `03 References/files/ragdoll-sledding/`).
- Санки v2: `models_v2\Sled_<Name>.fbx`, manifest (seat_point), `compare\`. IoU: Cardboard .89, Wooden .89, Turbo .88, Tube .87, Toboggan .87, Bobsled .86, Rocket .84, Aurora .84, Sleigh .78, Saucer .69.
- Пропсы/здания v3 (Codex): `models_v3\*.fbx`, `props_buildings.blend`, `compare\`. Слабые: ёлки (столбик дисков), арка, мастерская, крыша домика.
- Отчёты Codex: `codex_work\REPORT_*.md`. Листы сравнения: `codex_work\sleds_compare_sheet.png`, `props_compare_sheet.png`.

## Сделано 26.11 вечером
Круг 2 санок (Codex, `TASK_sleds_r2.md`): итоги в [[Ragdoll Sledding]], лист `codex_worksleds_r2_sheet.png`. Скрипт запуска починен (stdin). Владелец: запускать по ОДНОМУ Codex и только по его команде.

## Следующий шаг (ждёт «да» владельца)
Второй круг Codex по `D:\Studio\Exports\RagdollSledding\FEEDBACK1.md` — запускать ТОЛЬКО так:
`powershell -File C:\Users\maksg\Documents\rstudio-skills\claude-setup\codex\run-codex-blender.ps1 -WorkDir D:\Studio\Exports\RagdollSledding -TaskFile FEEDBACK1.md -Job round2` (в фоне). Скрипт сам подставляет `BLENDER_BASE.md` (скилл blender-image-to-3d, уроки, пайплайн мельницы, пороги IoU, bl_compare).
Потом: карта мешами в Blender по refs 05–08 (через тот же скрипт) → загрузка мешей от HyperVisor → расстановка в Studio (невидимые коллизии сверху) → UI (тема X-24) → звуки → тест первой минуты → ретро → отчёт владельцу CTA.

## Жёсткие правила (нарушал — владелец злился)
- Модели/карта только по референсам; карта/пропсы/здания — меши из Blender, не Parts Studio.
- Blender = Codex через скрипт-лаунчер, не Sonnet/Haiku. Codex free-план: ~10% месячного лимита за прогон (сброс 26.12).
- Каждый прогон агента → LESSONS → сразу в скилл (`claude-setup/LEARNING.md`, `blender-image-to-3d/references/roblox-lessons.md`), push + копия в `~/.claude/skills`.
- Ответы по референсам — по каждому фото: что увидел + смысл + куда записал. Перед вопросом владельцу — искать ответ в vault.
- Браузер: закрывать вкладки после задачи, никаких входов/passkey.
- Стиль кода владельца: без комментариев, warn на ошибки, файл целиком. Ничего не грузить в Roblox кроме разрешённого (меши этой игры от HyperVisor; вектор-иконки от группы 924166676).
- Vault-ветка: локально может быть `codex/new` — пушить `git push origin HEAD:main`.

## Хвосты вне игры
- SKATER: модуль Rig сделан; задачи 26.11 (R6, перезалив анимаций владельцем, R15-варианты) — в [[SKATER — Changes]]; IK отменён, код IK ещё в плейсе Untitled Game — убрать.
- CTA: тест на 2+ игроков и публикация (владелец), баг #5 ждёт ID из Error Report.
- `D:\ImportantPrograms\Git\tmp_skill` — мусорный файл, владелец удаляет сам.
