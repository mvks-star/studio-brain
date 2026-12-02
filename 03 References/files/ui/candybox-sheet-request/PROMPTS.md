# Candybox — промпты для листов элементов (2.12)

**Что грузить в ИИ** (эта папка, в каждый из 3 запросов):
- `00-full-reference-stuxfian.jpg` — весь экран, автор Stuxfian (X), 4K.
- `01-store-window-and-tabs.png` — окно магазина + вкладки под ним.
- `02-top-buttons.png` — большие верхние кнопки Sell / Base / Buy.
- `03-left-hud-tiles.png`, `04-right-hud-tiles.png` — плитки HUD.
- `05-hotbar-xp-bar-cash.png` — хотбар, полоса уровня, деньги.
- `06-card-closeup.png` — карточка товара крупно (видно рамки и шашечки).

**Три отдельных запроса, а не один.** На одном большом листе ИИ мельчит и путает детали.

**Зачем такие строгие правила:** с листа я режу каждый элемент в отдельный PNG и ставлю его в Roblox как 9-slice. Поэтому:
- элементы не касаются друг друга;
- фон одного ровного цвета;
- на плашках нет текста;
- рамка одинаковой толщины со всех сторон, иначе при растяжении углы ломаются.

---

## Общий блок (вставлять в начало каждого запроса)
```
You are making a game UI sprite sheet for slicing. Match the attached Roblox UI reference (author Stuxfian) EXACTLY in style:
- rounded corners; every element has a thin white outer rim, then a thick dark border tinted to the element's colour (navy on the window, dark green on green buttons, dark red on red), and a light inner highlight rim along the top;
- surfaces are bright glossy gradients with a subtle checkerboard pattern (squares slightly lighter than the surface) and faint diagonal light streaks;
- cartoony, clean, crisp vector-like edges.

Sheet rules (very important):
- Background: ONE solid flat colour #7F7F7F (neutral grey) everywhere, no gradient, no texture, no vignette. If you can output a real transparent PNG, use transparency instead.
- Every element sits alone in its own cell of an invisible grid, with at least 60 px of empty background between elements. Nothing touches or overlaps.
- NO text, NO numbers, NO letters anywhere on the sheet. Buttons, headers, tabs and cards are EMPTY plates.
- NO icons inside plates unless the item below asks for an icon.
- Straight front view, orthographic, no perspective, no tilt, no 3D rotation.
- No drop shadow, glow or blur outside the element's own outer rim.
- The border has the same thickness on all four sides; all four corners of an element are identical (it will be 9-sliced).
- Large and sharp: sheet at least 2048 px wide; keep elements big.
- Follow the exact order and layout given below, left to right, top to bottom.
```

## Запрос 1 — окно и его части
```
[common block]

Draw these elements, in this order:
Row 1: (1) an EMPTY window: cyan checker header bar on top + light blue-white body below, navy border, white outer rim, rounded corners, no title, no buttons; (2) the cyan header bar alone as a separate plate; (3) the light blue-white window body plate alone.
Row 2: header bars alone in other colours, same shape as (2): (4) green, (5) orange, (6) pink, (7) purple, (8) red.
Row 3: (9) red square close button, rounded, with a white X (the only symbol allowed); (10) the same red square button EMPTY; (11) small square green "+" button with a white plus; (12) the same green small button EMPTY; (13) a dark rounded pill for a currency counter, EMPTY.
Row 4: (14) one seamless checkerboard texture tile, 256x256, two very close shades of light grey, for tiling; (15) one diagonal light-streak overlay, white on the grey background, soft.
```

## Запрос 2 — кнопки, вкладки, плитки HUD
```
[common block]

Draw these elements, in this order (all EMPTY, no text):
Row 1: wide rounded buttons like "Sell / Base / Buy" at the top of the reference: (1) green, (2) blue, (3) orange, (4) pink, (5) purple, (6) red, (7) grey disabled.
Row 2: the same wide buttons in a PRESSED state (slightly darker, inner highlight smaller): (8) green, (9) blue, (10) orange.
Row 3: small rounded "Buy" button like inside the cards: (11) green, (12) grey disabled.
Row 4: tabs like "Food / Swords / Boosts" under the window: (13) active green tab, (14) inactive grey checker tab.
Row 5: square HUD tiles like "Rebirth / Stats / Index / Backpack", EMPTY (no icon, no label): (15) red, (16) green, (17) blue, (18) purple, (19) orange, (20) grey.
Row 6: (21) wide orange HUD button like "Store" on the left, EMPTY; (22) square hotbar slot, grey checker, normal; (23) the same hotbar slot SELECTED (green).
```

## Запрос 3 — карточки, полосы, мелочи
```
[common block]

Draw these elements, in this order (all EMPTY, no text, no item art):
Row 1: wide shop item cards like "Apple / Bananas / Cookie / Blueberries", same proportions (about 2:1), checker + diagonal light rays, card border tinted dark: (1) pink-to-red, (2) orange, (3) purple, (4) cyan-blue, (5) green, (6) gold-yellow.
Row 2: (7) the XP/progress bar TRACK alone (dark, rounded, long); (8) the progress FILL alone (green glossy, rounded, same height); (9) a round boost badge frame (gold coin style, empty centre); (10) a small red notification badge circle, empty.
Row 3: (11) a gold octagon coin icon (no letters); (12) a light rounded tooltip/price pill, empty; (13) a rounded light panel for a sidebar list, empty.
```

---
**Как вернуть:** сохрани три картинки в эту папку как `sheet-1-window.png`, `sheet-2-buttons.png`, `sheet-3-cards.png` (или кинь в чат). Дальше я:
1. режу листы на отдельные PNG;
2. меряю углы для 9-slice;
3. показываю, что получилось.

Загрузку в Roblox делаешь ты, я ничего не гружу.
