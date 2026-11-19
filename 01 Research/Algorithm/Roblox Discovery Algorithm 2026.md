---
type: research
tags: [algorithm, discovery]
status: draft
updated: 2026-11-19
---
# Roblox Discovery Algorithm 2026

## Факты
- **Июнь 2026 (официально):** Recommended For You смотрит не 7, а **28 дней** и напрямую меряет долгосрочное удержание; Roblox опубликовал список сигналов и их вес. [Roblox Newsroom](https://about.roblox.com/newsroom/2026/06/optimizing-discovery-great-games-reach-millions-players-roblox)
- Даже небольшое число игроков может дать игре шанс на показ больше людям. (там же)
- Search и Home/Discover — разные системы. [Bloxclips](https://www.bloxclips.com/articles/how-roblox-discovery-works)

## Из YouTube-батча 1 ([[rasdev]] > [[Tap]] > [[MoseyTube77]])
- 28 дней делятся на **D1 / D2–7 / D8–28**; 6 метрик: playtime, дни игры, реальные сессии, дни с друзьями, дни трат, Robux.
- Bounce проверяется **< 60 с** и **61–180 с**; playtime учитывается максимум **60 мин/игрок/день**.
- В ранжирование идут только игроки из Recommended For You; реклама/поиск/друзья — нет (но реклама ускоряет тест игры).
- Home > 90% трафика. Kids & Select: **100 engaged** (ноябрь 2026), держать > 25 за 60 дней, или 50k Robux экспресс-ревью.
- Видео на странице до +39% playtime; 16:9 картинка — то, что видно в поиске. Лайки — не сигнал.
- Подробности: [[New Rules of the Algorithm 2026 (rasdev)]], [[Roblox Is Easy Actually (rasdev)]], [[Roblox Changed the Algorithm (Mosey)]]

## Неофициально (❓ проверять)
- Bounce на первой сессии — сильный негативный сигнал. [rolearn.dev](https://rolearn.dev/insights/roblox-game-discovery-algorithm-2026/)
- Алгоритм в первую очередь не про CCU. [RoWatcher](https://rowatcher.com/news/what-the-roblox-algorithm-actually-rewards-in-2026-not-ccu)
- Внешний трафик (TikTok, YouTube, X) напрямую не ранжируется, но разгоняет сигналы. [dubit](https://dubit.io/library/what-makes-a-new-roblox-game-take-off)

## Отчёты для чтения
- [GameAnalytics — 2026 Roblox Benchmark Report](https://www.gameanalytics.com/reports/2026-roblox-report) → в NotebookLM

## Выводы
- Главное — **первые минуты** (не потерять игрока) и **возвращаемость за 28 дней**, а не пик онлайна.

Связано: [[AI Games on Roblox 2026]], [[Owner Report — AI Games on Roblox]]
