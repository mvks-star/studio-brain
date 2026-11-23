---
type: workflow
tags: [workflow, 3d, blender, prompts, gemini]
status: draft
updated: 2026-11-23
source: "@oddblockstudios, TikTok tt06/tt07/tt10 — [[TikTok — Batch 2026-11-23]]"
---
# Design Spec Method — 3D-модель по спеке с цифрами

Шаг **перед** сборкой в [[Low-poly Model Pipeline]]: картинки → спека с числами → Claude строит по спеке (не по картинкам) → сверка силуэтов. Идея автора: «context is key», «where there's no number, the agent guesses — guesses are where models break».

## Шаги
1. **Референсы (3 картинки одной вещи):** hero shot, turnaround, exploded diagram. Генерация — Nano Banana / Gemini владельца ([[Gamedev Priorities]]: правило генерации).
2. **Спека — делает vision-модель (Gemini),** не Claude: «Code isn't really good with vision».
3. **Claude строит по спеке + картинкам** одним промптом в Blender (Blender MCP).
4. **Сверка силуэтов** (Silhouette Method) — раунды до остановки роста; у автора 68 % → 92 % (1 раунд) → 94 % (4 раунда). У нас то же делает `bl_compare.py` в `blender-image-to-3d`.

## Промпт 1 — спека (для Gemini), дословно с экрана
```
Here are reference images of ONE [thing] for my [game] (hero, turnaround, exploded diagram).
Write a build spec a 3D modeller can follow, in markdown:
1. Overview: one paragraph
2. Proportions: length : height : width, and each part as a % of the total length
3. Parts list: back to front, with shape, size, how it attaches and exact counts
4. Colours: a hex code for every material and every glow
5. Glow parts: what lights up and how bright
6. Moving parts: what pivots, slides or animates
7. Conflicts: where the images disagree, trust the hero
Plain, precise, no fluff.
```

## Промпт 2 — сверка силуэтов (для Claude), дословно с экрана
```
Build a 3D model of [thing] that matches my reference images as closely as possible.
After each build, render the model's silhouette from the same angle as the reference,
overlay the two outlines, and score how much they overlap (IoU). Then crop into the areas
where the outlines disagree, fix those parts, and repeat until the match stops improving,
showing me the score each round.
```

## Пример спеки (GOBBLE RAIL, с экрана)
| Раздел | Содержимое |
|---|---|
| Proportions | length : height : width = 10.0 : 4.8 : 2.6; feather fan stock 0–22 %; roast turkey receiver 14–44 %; corn rails 42–82 %; wishbone muzzle 80–93 % |
| Exact counts | tail feathers exactly 13; ribs on the cranberry can 8; kernel rows per cob 10–12; pie coil rings 2 |
| Colours | roast skin #C86218; feather tips #FFD54F; cranberry gel #A00D2D; corn kernels #ECC22B; pie filling #E0711E; brass trim #C9A84C |
| Moving parts | trigger rotates back ~15° on fire; magazine drops along a 15° axis; wattle swings like a pendulum |
Спека в markdown (с экрана): «Feather fan stock: exactly 13 primary feathers, each 4 stepped colour segments · Corn rails: 40 % of the gun (42 % to 82 %), 10–12 rows of square kernels · Cranberry mag: cylinder with 8 ribbed rings, angled ~15° rearward · Feather tips: #FFD54F, emissive · Trigger: rotates back ~15° on fire».

## Правила владельца (23.11)
- **Экономия генераций:** hero + turnaround **одной картинкой** + exploded. Каждый ракурс отдельной картинкой — только если модель сложная или сверка не сходится (старое правило «по одному виду» — запасной режим).
- **Exploded diagram** — та же вещь, разобранная на части: из неё спека берёт список деталей и как они крепятся.
- **Moving parts** — отдельные объекты с пивотом на оси, чтобы экспорт и анимация в Studio работали сразу.
- **Рисовать, а не моделить мелочь:** у автора кукуруза — конус/цилиндр с нарисованными зёрнами вместо сотен кубиков; полигонов в разы меньше. Моделить только то, что меняет силуэт.
- Записано в скилл: `blender-image-to-3d` (Hybrid mode) + `references/design-spec.md`.

## Выводы
- Наш пайплайн уже меряет силуэт и детали; **не хватало списка чисел до сборки** — спека даёт агенту, с чем сверять каждую деталь (кол-во, %, hex).
- Сделать: добавить шаг 2 в `blender-image-to-3d` (Hybrid mode) и в [[Low-poly Model Pipeline]] после первого удачного прогона.
- Moving parts из спеки → сразу отдельные объекты/пивоты для анимации (связь с Animation Critic, см. источник).
