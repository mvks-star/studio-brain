---
type: workflow
tags: [workflow, team, roles]
status: active
updated: 2026-12-06
---
# Team (роли → скиллы)

Не 10 параллельных агентов (на Pro не хватит лимита), а **один продюсер** (главная сессия Claude) + **роли = скиллы**, которые включаются по очереди по [[Game in 3 Days Pipeline]]. Субагенты из `claude-setup` — только для тяжёлого: `builder` (код по готовой спеке), `reviewer` (свежий взгляд, визуал → Gemini), `explore-haiku` (поиск).

| Роль | Чем работает | Статус |
|---|---|---|
| Продюсер / планировщик | [[Game in 3 Days Pipeline]], [[Prompting Claude for Games]], [[V1 Build Order]] | ✅ |
| Аналитик рынка и роста | [[roblox-game-growth]] (Tizzy + creator playbook 2026) | ✅ |
| Геймдизайнер (цикл, первая минута, удержание) | [[First Minute Checklist]], [[Retention Hooks]], [[Monetization Models]] | ✅ заметки |
| Программист | Claude Code + Studio MCP, `builder` | ✅ |
| Второй агент (ревью, второе мнение, критика картинок) | [[Codex Agent]] — Codex CLI на подписке ChatGPT | ✅ работает (20.11) |
| UI/UX-дизайнер | [[roblox-ui-designer]] + ui-resources.com | ✅ |
| Аниматор UI | [[roblox-ui-motion]] | ✅ |
| VFX | [[roblox-vfx]], [[roblox-build-fx]] | ✅ |
| Левел-дизайнер / карты | [[roblox-map-builder]] | ✅ |
| Режиссёр катсцен | [[roblox-cutscenes]] | ✅ |
| Концепт-артист (картинки) | [[roblox-image-gen]], опц. [[Figma MCP Route]] | ⚠️ нет скрипта API |
| 3D-моделлер | [[blender-image-to-3d]], [[lowpoly-style]], [[image-to-sculpt]] (супер-опционально) | ⚠️ |
| **Свет и атмосфера** (Lighting, Atmosphere, Sky, пост-эффекты) | — | ❌ нет скилла |
| **Звукорежиссёр** (SFX, музыка, голос, «до-ре-ми») | [[Audio Workflow (ElevenLabs)]] + [[Sound Library]], [[Game Feel]] | ⚠️ воркфлоу есть, скилла нет |
| **Аниматор персонажей** (рига, анимации, по референсам) | [[Animation Pipeline]] (скилл `roblox-animation`, риги R6IK + R15 MrXen0) | ✅ v1 27.11 (методика, риги; первой анимации ещё нет) |
| **QA / плейтестер** (секундомер, баги, телефон) | [[First Minute Checklist]], `reviewer` | ⚠️ |
| Маркетолог (тамбнейлы, видео, реклама) | [[Thumbnail Testing]], [[Launch Checklist]] | ⚠️ без скилла |

**Каждый прогон учит скилл** (владелец 26.11): агенты читают скилл + уроки до работы, пишут `LESSONS.md` по ходу, продюсер сразу переносит уроки в скилл (`claude-setup/LEARNING.md`). 3D/Blender — через [[Codex Agent]] (Blender в фоне).

**Гипотеза ❓ (6.12): VFX — на Sonnet.** Пост [[rodesignerai — Frost Lance (Claude Sonnet VFX)]]: «Claude Sonnet + RoDesigner сделали это ледяное копьё с одного промпта» (47.6K просмотров). Не проверено: что такое RoDesigner (поиск не нашёл), сравнение «без RoDesigner» в ответах закрыто логином. Проверка: одна и та же VFX-задача по скиллу [[roblox-vfx]] на Sonnet и на Opus → сравнить листом кадров (video-breakdown) и расходом лимита; если Sonnet не хуже — VFX-рутину отдавать Sonnet.

**Дыры (❌)** закрываем по ходу игр: когда роль впервые понадобится в реальной игре — делаем для неё скилл из готовых практик, а не заранее.
