---
type: prompts
tags: [game, references, prompts, image-gen]
status: waiting-owner
updated: 2026-11-26
---
# Ragdoll Sledding — промпты референсов (8 картинок, сгруппировано)

Правило: модели и карта строятся **только по этим референсам** ([[Design Spec Method]]: одна картинка-разворот на группу ради экономии, по ракурсам отдельно — только если сложно). Генерирует владелец в Gemini (Nano Banana Pro) или ChatGPT. Сохранять в `D:\Studio\Exports\RagdollSledding\refs\` с именами `01_…08_`. Игра: [[Ragdoll Sledding]].

Общий стиль во всех промптах (одинаковый, чтобы всё сочеталось): *cartoony low-poly Roblox simulator style, chunky readable shapes, flat shading with soft gradients, bright saturated Christmas palette (snow white, ice blue, pine green, candy red, warm gold), no text unless asked.*

## 01 — Санки 1–5 (один лист)
```
Roblox game asset reference sheet, cartoony low-poly Roblox simulator style, chunky readable shapes, flat shading with soft gradients, bright saturated Christmas palette. Five sleds in one row on a plain light grey background, each shown in 3 small views stacked vertically: 3/4 hero view, side view, top view. Same scale for all, a seated cartoon character fits on each (seat area flat). 1) Cardboard Box sled with folded flaps and a rope handle, 2) classic Wooden slat sled with curled metal runners, 3) round red Plastic Saucer with two yellow handles, 4) long curled-front wooden Toboggan with a red cushion and side rope, 5) blue Inflatable Snow Tube with handles. Clean silhouettes, no text, no characters, orthographic feel, 16:9.
```
## 02 — Санки 6–10 (один лист)
```
Roblox game asset reference sheet, cartoony low-poly Roblox simulator style, chunky readable shapes, flat shading with soft gradients, bright saturated Christmas palette. Five premium sleds in one row on a plain light grey background, each in 3 small views stacked vertically: 3/4 hero view, side view, top view. Same scale, flat seat area for a character. 6) green racing Bobsled with an open cockpit and number stripe, 7) orange Turbo Sled with a rear spoiler and side fins, 8) silver Rocket Sled with a BIG rocket booster at the back and a flame, 9) Santa's Sleigh — red body, curled gold trim, gold runners, 10) futuristic Aurora Sled — dark crystal body with glowing cyan and purple aurora strips and crystal spikes. Each tier clearly cooler than the last. No text, no characters, 16:9.
```
## 03 — Пропсы склона и деревни (один лист)
```
Roblox game prop reference sheet, cartoony low-poly Roblox simulator style, chunky readable shapes, flat shading, bright Christmas palette, plain light grey background, every prop in a 3/4 view with a small front view under it, all in a neat grid with labels: pine tree small / medium / large with thick snow caps, wrapped gift box with ribbon and bow, tall striped candy cane pole, snowman with top hat and scarf, Christmas street lamp with garland, wooden fence segment with snow on top, snowy boulder, wooden zone sign post with a blank board, a snow kicker ramp made of packed snow and wood planks. No characters, 16:9.
```
## 04 — Здания (один лист)
```
Roblox game building reference sheet, cartoony low-poly Roblox simulator style, chunky shapes, flat shading, bright Christmas palette, plain light grey background. Three buildings, each shown 3/4 hero view + front view: 1) small snowy wooden cabin with glowing windows and a chimney, 2) Santa's Workshop — big festive wooden building with a red roof, snow, a clock tower, candy cane pillars and a big gift-shaped entrance, 3) a start gate arch over a sled start line, wooden posts with garlands and lights and a blank banner. No text, no characters, 16:9.
```
## 05 — Ключевой арт всей карты (вид сбоку-сверху)
```
Roblox game key art, cartoony low-poly Roblox simulator style, bright saturated Christmas palette, sunny winter morning. A giant snowy mountain seen from the side at 3/4 high angle: at the very top a cozy hub plaza with a start gate and wooden shops; a wide straight sledding run goes down the mountain lined with pine trees, lamps and candy canes; at the bottom a big snow kicker ramp launches riders into the air over a long valley; the valley below is split into colorful zones going into the distance — snowy village, pine forest, frozen lake, ice caves, candy cane valley, and at the far end Santa's Workshop at the North Pole with northern lights. Tiny ragdoll characters flying through the air off the ramp. Wide 16:9, no text.
```
## 06 — План карты сверху (для сборки)
```
Top-down orthographic level layout map for a Roblox sledding game, clean game-design blueprint style with flat colors, white background, simple icons, labeled in English. Layout from top of image to bottom: HUB plaza (start gate with 9 sled lanes, shop stalls, leaderboards, spawn), a straight downhill SLED RUN about 10 times longer than the hub with trees and lamps along both edges, a short flat runout, the RAMP (kicker), then the long LANDING VALLEY divided into 7 colored zone bands with distance labels: Village 0, Pine Forest 150, Frozen Lake 400, Ice Caves 900, Candy Cane Valley 1800, North Pole 3500, Santa's Workshop 6000. Show where trees, houses, lake, caves and candy canes go in each zone. Vertical 9:16.
```
## 07 — Зоны долины (6 видов в одной сетке)
```
Roblox game environment mood board, cartoony low-poly Roblox simulator style, bright saturated Christmas palette, 3x2 grid of six ground-level views of the same long snowy valley, each a different zone: 1) snowy Village with cabins and lamps, 2) dense Pine Forest, 3) Frozen Lake with shiny blue ice and skating marks, 4) Ice Caves with big glowing blue crystals, 5) Candy Cane Valley with giant candy canes, gingerbread and lollipops, 6) North Pole with Santa's Workshop, reindeer stable and northern lights. Consistent style and lighting, no text, 16:9.
```
## 08 — Хаб на вершине
```
Roblox game hub lobby concept, cartoony low-poly Roblox simulator style, bright saturated Christmas palette, sunny winter morning, 3/4 high angle view of a cozy snowy plaza on top of a mountain: a big wooden start gate arch with garlands above 9 sled lanes leading to a steep downhill run, a sled shop stall with sleds on display racks, an upgrades stall, a rebirth shrine with a glowing star, two leaderboard boards with 3 podium statues, Christmas tree in the center, fences and lamps around the edge, snowy pine trees, view down the mountain in the background. No text, 16:9.
```

## Что потом делаю с картинками
1. Модели: на каждую группу — спека по Design Spec Method (Gemini/ vision), Blender по спеке, сверка силуэтов с референсом (IoU) до остановки роста, превью рядом с референсом тебе.
2. Карта: `roblox-map-builder` workflow — план (06) → блокаут → оформление по 05/07/08 → проверка скринами с тех же ракурсов.

## 27.11 — санки по одному виду на картинку (для сложных санок, route A+)
Зачем: на общем листе на одни санки ~250 px, мало для резных деталей. Вход для Gemini — карточка санок из `03 References/files/ragdoll-sledding/sleds_r3/refs/for_gemini/<NN>_<Name>.png` (hero, сбоку и сверху того же объекта).
Сохранять: `sleds_r3/refs/views/<Name>_<view>.png` (view = side, top, front, back).

Базовый текст (вставить вместе с картинкой-карточкой):
```
This image shows ONE sled from three angles (3/4 view on top, side view in the middle, top view at the bottom).
Create an orthographic <VIEW> view of exactly this same sled, no perspective. Keep the identical design, proportions,
shapes, ornaments, materials and colors — do not add, remove or redesign anything. Cartoony low-poly Roblox game asset
style, flat shading with soft gradients, as in the input. Centered, the whole sled visible and filling about 80% of the
image width, plain flat light grey background (#E8E8E8), no ground, no shadow, no text, no labels. Square image, 2048 x 2048.
```
`<VIEW>`, по очереди:
1. `SIDE view, the front of the sled pointing to the RIGHT of the image`
2. `TOP view, looking straight down, the front of the sled pointing to the TOP of the image`
3. `FRONT view, the front of the sled facing the camera`
4. `BACK view, the back of the sled facing the camera`
