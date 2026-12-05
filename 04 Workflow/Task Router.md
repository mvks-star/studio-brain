---
type: workflow
tags: [workflow, router]
status: active
updated: 2026-12-02
---
# Task Router — с чего начать любую задачу

**Правило (владелец 2.12):** первым сообщением по задаче Claude называет строку отсюда и открывает её заметку и скилл. Нет подходящей строки → стоп: спросить владельца или дописать строку. Скилл слабый → сказать и сначала починить скилл, не обходить. Ничего «с воздуха».

| Задача | Сначала открыть (vault) | Скилл | Референс / эталон | Готово, когда… | Урок писать в |
|---|---|---|---|---|---|
| **Новая система (скриптер)** | [[Systems Roadmap]], `03 References/Systems` (SKATER), игры владельца (Cheese, CTA) | `roblox-starter-kit` | готовая система, которую переносим | проверено в Play в [[Ragdoll Sledding]], настройки в Config, раздел в `SKILL.md` | `roblox-starter-kit/SKILL.md` |
| Окно / HUD / подключить UI к коду | лист дефолтной темы `03 References/files/ui/theme-sheets/`, раскладки `03 References/X-*` | `roblox-ui-designer` + `roblox-ui-motion` | раскладку берём с референса, **вид — только дефолтная тема Studs (Bespoke)** | скрин рядом с референсом, владелец «ок» | `roblox-ui-designer` lessons |
| Анимация персонажа | [[Animation Pipeline]] | `roblox-animation` | видео владельца / игры | три панели + видео в замедлении, **владелец утвердил** | `roblox-animation/references/lessons.md` |
| 3D-модель | [[Low-poly Model Pipeline]], [[Codex Agent]] | `blender-image-to-3d` через `run-codex-blender.ps1` | картинки-референсы от владельца | лист сравнения, IoU по порогам | `blender-image-to-3d/references/roblox-lessons.md` |
| Воксель / LEGO-модель | [[lihfolk-stud-voxel — review 2026-12-01]] | `stud-voxel-creatures` | примеры пака | рендер рядом с референсом | скилл |
| Карта / уровень | [[Ragdoll Sledding — Reference Prompts]] | `roblox-map-builder` | референсы карты | пробежка в Play | скилл |
| VFX | [[VFX Compare Loop]], [[VFX Studio Catalog]] | `roblox-vfx`, `roblox-build-fx` | клип эффекта | сравнение кадров | скилл |
| Катсцена | — | `roblox-cutscenes` | видео | просмотр владельцем | скилл |
| Новая игра (идея → V1) | [[Game in 3 Days Pipeline]], `Templates/Game Analysis.md` | `roblox-game-growth` | растущие игры недели | заметка `02 Games/<игра>.md` по шаблону | заметка игры |
| Референс от владельца | [[Reference Intake]] | — | — | файл в vault + заметка + ответ по каждому фото | — |
| Видео / YouTube разбор | [[NotebookLM Workflow]] | `video-breakdown` | — | выжимка в `05 Sources` | — |
| Рынок / рост / алгоритм | [[Roblox Discovery Algorithm 2026]] | `roblox-game-growth` | — | заметка с источниками | скилл |
| **Копия 1:1 по референсу** (окно, HUD, модель, тайминг анимации/VFX) | [[Replicate Mode]] | `replicate-mode` + скилл роли (UI / Blender / анимация) | скрин, видео или картинки владельца | гейт `GATE PASS`, проверка `teacher_grade.py`, один взгляд агента/Gemini на доску, **владелец «ок»** | `replicate-mode/references/lessons.md` |

Связано: [[Home]], [[Glossary]], [[Vault Audit 2026-12-02]]
