---
type: reference
tags: [reference, skills, github, discord]
status: active
updated: 2026-11-21
source: "Discord-пост со ссылками на GitHub; клоны --depth 1 прочитаны 21.11 без установки"
platform: discord
---
# Discord — Roblox Claude Skill Repos

Источник: Discord-пост со ссылками. Разбор: [[Reference Intake]] · План: [[Next — Discord batch 2026-11-21]] · Связано: [[Skills Index]], [[Starter Kit]], [[VFXmith]].

## Безопасность (все 7, 21.11)
Склонированы в изолированную папку, git-хуки выключены, ничего не запускалось и не ставилось.
- **Бинарников нет:** ни `.exe/.dll/.ps1/.bat`, ни `.rbxm/.rbxl`, ни архивов.
- **Хуков Claude нет:** нет `settings.json`, `hooks`, `.mcp.json`.
- **Нет** `curl | sh`, `Invoke-Expression`, base64, вебхуков, `require(<id>)`. `loadstring/getfenv`, токены и вебхуки встречаются только как текст в документации (обычно «так не делать»).
- `subprocess` — только `git` и валидаторы в двух репо (`roblox-brain`, `rbsmithy`).
- Их установка идёт через `npx skills add` (качает с npm). Нам не нужно: если что-то берём, копируем нужные `.md` руками.
- **Вывод: вредоносного нет.** Лицензии: MIT у 5. У `roblox-game-skill` и `sentinelcore/roblox-skills` **лицензии нет** → идеи брать можно, текст и код копировать нельзя.

## Что каждый даёт нам
| # | Репо | Что это | Польза для нас | Оценка |
|---|---|---|---|---|
| 1 | [Task-Research](https://github.com/Boking234/Task-Research) (MIT, 9 файлов) | Скилл «сначала изучи, потом делай»: оценивает сложность задачи 1–5 (масштаб, новизна, риск, интеграция), читает 0/3/5/7 статей, даёт чек-лист приёмов и ловушек, после работы проверяет по нему с доказательствами, сохраняет находки в кэш | Ровно наша боль «сделал не то → переделал» (как с IceSlam). Кэш находок = наш vault. Уровень 1–2 без исследования, 3+ с чек-листом | ⭐ **Брать** (адаптировать под vault) |
| 2 | [roblox-game-skill](https://github.com/brockmartin/roblox-game-skill) (нет лицензии) | Один большой скилл: 16 справочников (боёвка, инвентарь, VFX, безопасность, DataStore…), 7 шаблонов жанров, 7 процессов (новая игра, отладка, аудит безопасности/монетизации/скорости, чек-лист публикации) | **Шаблоны жанров** и **аудиты** — то, чего нет в [[Starter Kit]] | Идеи (без копирования) |
| 3 | [Stud-UI-Clean-Roblox](https://github.com/TemporaryLooker22/Stud-UI-Clean-Roblox) (MIT) | UI-кит в стиле топ-симуляторов: `StudUI.luau` (кнопки, окна, карточки), `StudMotion.luau` (анимации), **1 022 иконки** с id, токены, 7 типов экранов, чек-лист | Наш `roblox-ui-designer` (тема Studs) уже близок. Ценное: **каталог 1 022 иконок** и **чек-лист «почему UI выглядит дёшево»** | ⭐ Брать иконки + чек-лист |
| 4 | [sentinelcore/roblox-skills](https://github.com/sentinelcore/roblox-skills) (нет лицензии, 8 файлов) | 7 коротких скиллов: монетизация, DataStore, Remote, GUI, безопасность, анимации, скорость | Базовое, у нас и в 5–6 есть глубже | Пропустить |
| 5 | [roblox-suite](https://github.com/nonlooped/roblox-suite) (MIT, 218 файлов) | 17 скиллов-справочников по API, у каждого источники с датой проверки + тесты (evals). Отлавливает устаревшие API (`Humanoid:LoadAnimation`, `SetAsync` вместо `UpdateAsync`) | «Правильные API сегодня» для кода кита. Особенно: `roblox-npcs`, `roblox-teleport`, `roblox-physics`, `roblox-testing`, `roblox-audio` | Брать выборочно |
| 6 | [roblox-brain](https://github.com/TabooHarmony/roblox-brain) (MIT, 29 скиллов) | 4 набора: Core (Luau, архитектура, сеть, безопасность, данные, скорость), Gameplay (камера, ввод, NPC, свет, звук, локализация), **Design** (геймдизайн, психология игрока, рост, аналитика, монетизация), Tools (Studio MCP, публикация) | **Design-набор** — для [[Gamedev Priorities]] и анализа игр; `roblox-publish-checklist`; `roblox-analytics` | ⭐ Брать Design + публикацию |
| 7 | [rbsmithy](https://github.com/gogolumo/rbsmithy-roblox-claude-skill) (MIT Free; есть платный Pro) | Большой скилл: ~60 «плейбуков» (анти-эксплойт ревью, DataStore не сохраняет, баги камеры/NPC, разбор механики конкурента, ревью core loop, A/B-тест, 3D-модель для Roblox, план обновления…), шаблоны, системы | Плейбуки «симптом → шаги» для отладки и ревью; `competitor-mechanic-analysis`, `core-loop-review`, `create-roblox-ready-3d-model` (к Blender-скиллу) | Брать 5–8 плейбуков |

## Чего нам не хватает (предложения)
**Для [[Starter Kit]]:**
1. **Безопасность сервера** — единый слой проверок для RemoteBank (кулдаун, лимит частоты, проверка аргументов, дистанции) + плейбук «анти-эксплойт ревью» перед релизом. Источники: roblox-brain `roblox-security`, rbsmithy `anti-exploit-review`.
2. **Аналитика** — воронки AnalyticsService (туториал, первая покупка, спин, удержание D1). Источники: roblox-brain `roblox-analytics`; в Studio есть скилл `rbx-instrument-analytics`.
3. **Чек-лист публикации** — иконка, тамбнейлы, описания, проверка на телефоне, производительность, локализация. Источники: roblox-brain `roblox-publish-checklist`, roblox-game-skill `publish-checklist`.
4. **Шаблоны жанров** поверх кита: симулятор, тайкун, обби — какие модули кита включать и что добавить. Идея из roblox-game-skill.
5. **Тесты модулей** кита (Economy, Daily, Codes) — roblox-suite `roblox-testing` + Studio-скилл `rbx-unit-test`.
6. **Иконки** — каталог 1 022 id из Stud-UI в [[Kit Libraries]].
7. **Локализация** (позже) — roblox-brain `roblox-localization`.

**Для работы в studio-brain:**
8. **Task-Research как способ работы** — перед задачей уровня 3+ чек-лист «приёмы и ловушки» + поиск в vault; после — проверка по чек-листу и запись находок в vault.
9. **Design-знания** — геймдизайн, психология игрока, рост, монетизация → в `01 Research` и к [[Gamedev Priorities]].
10. **Плейбуки отладки** — «DataStore не сохраняет», «камера», «NPC смотрит не туда» и т. п. → `04 Workflow/Debug Playbooks`.
11. **Разбор конкурента и core loop** — шаблоны rbsmithy к `Templates/Game Analysis`.
12. **Блокировка устаревших API** — список «старое → новое» из roblox-suite в наш Luau-стиль.
13. **NPC / боёвка** — roblox-suite `roblox-npcs` + roblox-game-skill `combat-systems` (идеи) → база для будущего R6-скилла.

## Выводы
- Вредоносного нет ни в одном. Ставить через `npx` не нужно: берём только нужные куски вручную, MIT — с указанием авторства.
- Самое ценное: **Task-Research** (метод), **roblox-brain Design + publish**, **Stud-UI иконки**, **rbsmithy плейбуки**, **roblox-suite** как «правильные API».
- Решение по каждому пункту — за владельцем.
