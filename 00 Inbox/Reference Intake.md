---
type: workflow
tags: [workflow, inbox, references]
status: active
updated: 2026-11-20
---
# Reference Intake (как Claude принимает референсы)

С 20.11 владелец присылает референсы (YouTube, TikTok, X, Discord, скрины, PDF). На них растёт vault и анализ. Связано: [[Разбор сохранённого]], [[X Inbox (2026-11)]], [[YouTube Queue for NotebookLM]], [[Home]].

## Сразу при получении (в той же сессии)
1. Файл (скрин, кадр, PDF, видео) → `00 Inbox/files/YYYY-MM-DD/`. Картинки из чата Claude сохраняет сам, иначе они теряются.
2. Заметка по [[Reference Capture]] (шаблон в `Templates/`) → `00 Inbox/`.
3. Ссылки без файла — тоже заметка: что за ссылка, что ожидается увидеть.
4. Видео: транскрипт, если доступен; иначе кадры через браузер; длинное — в [[YouTube Queue for NotebookLM]]. Всегда писать, как смотрели; не смотрели — ❓.

## Разбор (пачкой, когда накопится)
- Тема → папка: UI/VFX/билды/стиль → `03 References/`, рынок/алгоритм/авторы → `01 Research/`, выжимки видео → `05 Sources/`, механики под игру → `02 Games/<игра>/`.
- Каждая заметка ссылается на скилл ([[Skills Index]]) или игру — иначе висит в графе.
- Повторяющийся приём → правило в скилл (через репозиторий `rstudio-skills`) + строчка «Выводы».
- Визуальная критика пачки — можно отдать [[Codex Agent]] (`codex exec -i`).

## Журнал
| Дата | Что пришло | Куда легло |
|---|---|---|
| 2026-11-21 | 6 Discord-постов: мастер-промпт vault, R6-боёвка/Rovfx, low-poly самолёты (3 фото), low-poly skill enzo (2 фото), 7 GitHub-репо, video-breakdown Daniel | `00 Inbox/Discord — *`, файлы `00 Inbox/files/2026-11-21/`, план [[Next — Discord batch 2026-11-21]] |
| 2026-12-06 | 31 пост X: UI-паки и окна, анимации GUI, иконки (Gvesster), VFX (miniansoti, Frost Lance, FlipFX), модели и карты | хаб [[X Posts 2026-12-06]], 28 заметок `03 References/` + `05 Sources/miniansoti — …`, файлы `03 References/files/x-posts-2026-12-06/` |
