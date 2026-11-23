---
type: plan
tags: [plan, next, discord]
status: active
updated: 2026-11-21
---
# Next — Discord batch 2026-11-21

Что обсуждаем/делаем в следующий раз. Посты сохранены, **анализ фото и видео ещё не делали** (просьба владельца). Связано: [[Reference Intake]], [[Home]].

## Напомнить владельцу
- [x] Третий лист («VIDEO READ») — прислан повторно 21.11, сохранён.
- [x] VFX-клип для теста video-breakdown — не нужен: проверено на ice_slam (21.11).
- [x] Фото к посту Daniel — прислано 21.11 (2 листа: Daniel и комментатор jd9s), см. [[Discord — Video Breakdown Pipeline (Daniel)]].
- [x] Системы SKATER STUDIOS получены как .rbxm (плейс, папка `SKATER RBXM FILES`), разбор в ([[Discord — SKATER STUDIOS Systems & Rovfx]]).
- [x] Rovfx — https://discord.com/invite/rovfx (Discord-сервер, референсы R6/VFX).
- [x] Все 13 систем SKATER STUDIOS разобраны 21.11 ([[SKATER STUDIOS]]). Анимации — перезаливать только при реальном использовании; оружие и рукопашка остаются R6 (решение 22.11).
- [x] Ещё фото к посту enzo — уже присланы 22.11 (пиратский набор, кристаллы, лёд), лежат в заметке ([[Discord — Low-poly Modeling Skill (enzo)]]).

## Владелец решает
- [x] 7 GitHub-репо разобраны 21.11, выбор в [[External Skills]]. Заметка перенесена в `05 Sources/External Skills`.
- [x] Мастер-промпт для vault: решено 21.11 ничего не брать, заметка удалена.

## Новые скиллы (после обсуждения)
1. **video-breakdown** — «читать» видео: препроцессинг (кадры, склейки, вспышки, тряска, тайминги в мс, цвета) → лист-разбор → сборка в Roblox по vault. На нём будет стоять весь анализ референсов. Источник идеи: [[Discord — Video Breakdown Pipeline (Daniel)]].
   - ✅ v0 готов 21.11: ffmpeg 9.0.2 поставлен (gyan.dev, 314 МБ, Defender чисто), скрипт `rstudio-skills/video-breakdown/scripts/breakdown.pl` (ветка `video-breakdown`), проверен на синтетическом клипе: вспышки, склейка и стоп-кадры найдены точно. Дальше: тест на реальном VFX-клипе владельца; v1 — фазы, shake, палитра по ярким пикселям (идеи из третьего листа).
   - ✅ 21.11: ветки `video-breakdown` и `starter-kit-v0` слиты в `main`, оба скилла стоят в `~/.claude/skills`.
   - ⏸ **Опционально (v1):** фазы (замах / удар / разлёт / остаток / затухание), тряска камеры, палитра только по ярким пикселям. Делать, если на R6/R15-системах не хватит разбора тряски.
2. **Low-poly модели и текстуры в Blender** — самолёты, пропсы, декор, элементы карт ([[Discord — Low-poly Planes (Blender)]], [[Discord — Low-poly Modeling Skill (enzo)]]). База: [[lowpoly-style]], [[blender-image-to-3d]]. [[image-to-sculpt]] — супер-опционально.
3. **Системы SKATER STUDIOS** — 9 систем, R15 по умолчанию, R6 опционально, план в [[Discord — SKATER STUDIOS Systems & Rovfx]] ([[roblox-vfx]]).

## Отложено
- Первая игра на [[Starter Kit]] — пауза (20.11).
- Rebirth — опционально, только для симуляторов.
