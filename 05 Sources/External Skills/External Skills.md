---
type: source
tags: [source, skills, external, mit]
status: active
updated: 2026-11-21
source: "GitHub, клоны --depth 1 от 21.11 (коммиты указаны ниже), все MIT"
---
# External Skills — что взяли из чужих репозиториев

Выбор владельца 21.11 из разбора [[Discord — Roblox Claude Skill Repos]]. Файлы скопированы **без изменений**, рядом их `LICENSE` (MIT, авторство сохранено). Это справочники для чтения, а не установленные скиллы.

| Папка | Откуда (коммит) | Что внутри | Когда читать |
|---|---|---|---|
| `roblox-brain/roblox-growth-design` | [TabooHarmony/roblox-brain](https://github.com/TabooHarmony/roblox-brain) `ceee4aa` | рост игры: удержание, вирусность, онбординг, обновления | дизайн новой игры, [[Gamedev Priorities]] |
| `roblox-brain/roblox-monetization` | то же | геймпассы, продукты, цены, этика | магазин в [[Starter Kit]] |
| `roblox-brain/roblox-player-psychology` | то же | мотивация, награды, прогрессия, привычки | петли наград, Daily, Spin |
| `roblox-brain/roblox-analytics` | то же | AnalyticsService: воронки, экономика, свои события | аналитика в ките |
| `roblox-brain/roblox-publish-checklist` | то же | чек-лист перед публикацией | перед каждым релизом |
| `stud-ui-clean/icon-catalog.md` | [TemporaryLooker22/Stud-UI-Clean-Roblox](https://github.com/TemporaryLooker22/Stud-UI-Clean-Roblox) `7ae67f3` | **1 022 иконки** с `rbxassetid` (валюта, предметы, питомцы, UI, соцсети…) | любые иконки в UI, см. [[Kit Libraries]] |
| `rbsmithy/anti-exploit-review.md` | [gogolumo/rbsmithy](https://github.com/gogolumo/rbsmithy-roblox-claude-skill) `bee6014` | проверка игры на дыры для читеров | перед релизом, после новых Remote |
| `rbsmithy/competitor-mechanic-analysis.md` | то же | разбор механики конкурента | анализ чужих игр, `Templates/Game Analysis` |
| `rbsmithy/create-roblox-ready-3d-model.md` | то же | 3D-модель, готовая для Roblox | ⏳ **тест 21.11**: сундук из 22 деталей в Studio, без Blender ([[rbsmithy_test_chest.jpg]]); ждёт решения владельца — оставить или убрать |
| `roblox-suite/roblox-physics` | [nonlooped/roblox-suite](https://github.com/nonlooped/roblox-suite) `c714ea4` | констрейнты, коллизии, сетевое владение + 4 примера (дверь, платформа, подвеска, машина) | супер-опционально, когда нужна физика |

**Свежесть (проверено 21.11):**
- Последние коммиты: roblox-brain 2026-10-14, Stud-UI 2026-10-19, rbsmithy 2026-11-05, roblox-suite 2026-11-20.
- Даты ревью в файлах (`last_reviewed`): roblox-brain 2026-09-20…10-14, roblox-physics 2026-06-17…09-19. Цифры в психологии — отчёт Roblox за Q2 2026.
- В плейбуках rbsmithy и каталоге иконок своих дат нет. Плейбуки — это процесс, а не API. По иконкам: id могут удалить, так что проверять `IsLoaded` при использовании.

Не берём: `brockmartin/roblox-game-skill`, `sentinelcore/roblox-skills` (нет лицензии + дублируют).

Проверка API: [[API Check]].
