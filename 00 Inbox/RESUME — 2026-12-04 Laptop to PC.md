---
type: resume
tags: [resume, vault, ui, starter-kit]
status: active
updated: 2026-12-04
---
# RESUME 4.12 — переезд ноутбук → ПК (читать первым)

## На ПК сначала
1. `git pull` в **studio-brain** (ветка может быть `codex/new` → пушить `git push origin HEAD:main`), **rstudio-skills**, **r-projects**. На 04.12 все три запушены, ноутбук чистый (кроме `.blend1`-бэкапов Blender, они не нужны).
2. Скиллы из `rstudio-skills` скопировать в `~/.claude/skills` (как минимум `roblox-ui-designer`, `claude-setup`, `roblox-starter-kit`, `video-breakdown`).
3. **Память Claude** — копия в [[Claude Memory Backup/README|04 Workflow/Claude Memory Backup]]: попросить Claude восстановить недостающие файлы памяти на ПК.
4. Studio: открыть **Ragdoll Sledding** (71929033659605) и проверить `StarterGui.ShopShowcase`. Если его нет (плейс не сохранили на ноутбуке) — пересобрать скриптом `rstudio-skills/roblox-ui-designer/kit/examples/build_shop_showcase.luau` (execute_luau в Edit).

## Правила, введённые 2.12–3.12 (важно)
- **[[Task Router]] — вход в любую задачу**, первым правилом в `CLAUDE.md`: назвать строку, открыть её заметку и скилл; «ничего с воздуха». Роль Claude — скриптер.
- **UI: с референсов только раскладка, вид — одна дефолтная тема Studs (Bespoke).** Новые темы — только через лист элементов. Владельцу не писать коды вроде «X-24» — говорить, чей пак, и показывать картинку.
- Слова (воркфлоу, пайплайн, бриф…) — [[Glossary]]. Аудит vault — [[Vault Audit 2026-12-02]].
- Загрузки: от группы Exotusizm Studios (924166676) через Studio **не работает** (Open Cloud 403); `upload_image` грузит только с личного аккаунта — **каждый раз отдельное «да» владельца**.

## Сделано 2.12–3.12
- Vault: Task Router, Glossary, аудит; удалены старые RESUME и дубль handoff (живое перенесено в [[RESUME — 2026-12-02 Kit + Combat paused]]).
- Скилл UI: папка `etalons/` (раскладки CfxZidan, проверка-ворота, `kit/etalon-compare.ps1`), Playtime Rewards в Studs (ждёт «ок»).
- **Листы дефолтной темы Bespoke** (из Catch the Artist, ~80 элементов): [[Bespoke Default Theme Sheets]], файлы `03 References/files/ui/theme-sheets/`.
- Candybox: референсы + промпты, 4 цветных листа от ИИ, серый мастер + градиенты — **проверен и отклонён владельцем** («без серого»), файлы оставлены (`03 References/files/ui/candybox-sheet-request/`, скрипты в `tools/`). 6 картинок загружены с личного аккаунта (ids в [[Assets Registry]]).
- **Витрина UI: Robux Shop** в теме Studs с анимациями — в Ragdoll Sledding `StarterGui.ShopShowcase`, рецепт в `ux-patterns.md`, скрины `03 References/files/ui/showcase/`. Ждёт отзыва владельца/овнера.
- **Разбор игры [[Cast For Fish]]** (13.35M визитов за 23 дня, «100% ИИ»): 2 видео + 45 кадров в vault, все системы и цены. Список систем, которых нет в ките, — в заметке, **в [[Systems Roadmap]] ещё не перенесён** (следующий шаг).
- Cheese Horror: работа над скинами крыс v2 с ноутбука запушена (`03 References/files/cheese-horror/rat-skins/`).

## Открыто / ждёт владельца
- Ок на Playtime Rewards (Studs) — скрин переслан владельцу 6.12, ждём ответ.
- ~~Robux Shop витрина~~: **6.12 владелец — «хуйня», отклонено.** Не развивать, рецепт в `ux-patterns.md` не считать эталоном.
- ~~Системы Cast For Fish → roadmap~~: 5.12 владелец решил системы заранее не строить, делать по ходу игры (см. [[Systems Roadmap]]).
- ~~Бой~~: убран из плана 5.12. Скилл анимаций апгрейдим референсами (5.12).
