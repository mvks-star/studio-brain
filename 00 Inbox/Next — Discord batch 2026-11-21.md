---
type: plan
tags: [plan, next, discord]
status: active
updated: 2026-11-21
---
# Next — Discord batch 2026-11-21

Что обсуждаем/делаем в следующий раз. Посты сохранены, **анализ фото и видео ещё не делали** (просьба владельца). Связано: [[Reference Intake]], [[Home]].

## Напомнить владельцу
- [ ] Прислать ещё раз **третий лист** (интерфейс «VIDEO READ», фазы WIND-UP…FADE) — не сохранился, был прислан посреди работы.
- [ ] Короткий реальный VFX-клип (5–15 с) для теста video-breakdown.
- [x] Фото к посту Daniel — прислано 21.11 (2 листа: Daniel и комментатор jd9s), см. [[Discord — Video Breakdown Pipeline (Daniel)]].
- [ ] Видео/фото к посту про R6-боёвку и ссылку на Rovfx ([[Discord — R6 Combat & Rovfx]]).
- [ ] Видео бесплатных систем **SKATER STUDIOS** (по ним сделана боёвка из поста).
- [ ] Ещё фото к посту enzo, если нужны ([[Discord — Low-poly Modeling Skill (enzo)]]).

## Владелец решает
- [ ] Пройтись по 7 GitHub-репозиториям и сказать, что брать из каждого ([[Discord — Roblox Claude Skill Repos]]).
- [ ] Что берём из мастер-промпта для vault ([[Discord — Vault Master Prompt]]) — предварительные выводы в заметке.

## Новые скиллы (после обсуждения)
1. **video-breakdown** — «читать» видео: препроцессинг (кадры, склейки, вспышки, тряска, тайминги в мс, цвета) → лист-разбор → сборка в Roblox по vault. На нём будет стоять весь анализ референсов. Источник идеи: [[Discord — Video Breakdown Pipeline (Daniel)]].
   - ✅ v0 готов 21.11: ffmpeg 9.0.2 поставлен (gyan.dev, 314 МБ, Defender чисто), скрипт `rstudio-skills/video-breakdown/scripts/breakdown.pl` (ветка `video-breakdown`), проверен на синтетическом клипе: вспышки, склейка и стоп-кадры найдены точно. Дальше: тест на реальном VFX-клипе владельца; v1 — фазы, shake, палитра по ярким пикселям (идеи из третьего листа).
2. **Low-poly модели и текстуры в Blender** — самолёты, пропсы, декор, элементы карт ([[Discord — Low-poly Planes (Blender)]], [[Discord — Low-poly Modeling Skill (enzo)]]). База: [[lowpoly-style]], [[blender-image-to-3d]]. [[image-to-sculpt]] — супер-опционально.
3. **R6-боёвка** (хитбоксы, комбо, VFX) — после видео SKATER STUDIOS и Rovfx ([[roblox-vfx]]).

## Отложено
- Первая игра на [[Starter Kit]] — пауза (20.11).
- Rebirth — опционально, только для симуляторов.
