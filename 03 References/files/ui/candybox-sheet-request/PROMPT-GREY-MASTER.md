# Candybox — серый мастер-лист (идея владельца 2.12)

**Идея:** вместо 5–7 цветных копий одной формы грузим **одну серо-белую** картинку, а цвет даём в Studio через `UIGradient` (или `ImageColor3`). Градиенты берём с цветных листов, которые уже есть.

**Плюсы:**
- 1 asset id на форму вместо 7: меньше загрузок, меньше памяти и трафика у игрока;
- цвет меняется прямо в Studio;
- ложится на роли цветов UIKit (Primary, Danger…).

**Проверено 2.12:** `tint-test-grey-to-green.png`. Серая кнопка + градиент зелёной ≈ настоящая зелёная.

**Правила мастера:**
1. **Заливка почти белая**, не средне-серая. Покраска в Roblox только умножает цвет и не может сделать светлее, иначе выйдет тускло (первый прогон теста).
2. **Шашечки и блики слабые**, ±5–8% яркости.
3. **Тёмная рамка — тёмно-серая.** После покраски она сама станет тёмно-зелёной, тёмно-синей и т. д.
4. **Белого внешнего ободка в картинке нет.** Его рисует `UIStroke` в Studio, иначе он перекрашивается.
5. **Фон листа — чистая маджента #FF00FF.** В серых элементах её нет, поэтому вырезать проще всего.

## Промпт (вставлять в ИИ вместе с референсами Candybox и цветными листами)
```
Make a GREYSCALE master sprite sheet of this game UI (attached: Roblox UI by Stuxfian + my coloured element sheets). Same shapes, same rounded corners, same borders, same checker pattern and light streaks, but with NO colour: every element is greyscale so I can tint it later in the game engine.

Greyscale rules (very important):
- Fill = very light grey to white (about #E6E6E6 at the bottom to #FFFFFF at the top). Not mid grey.
- Checkerboard pattern and diagonal light streaks are VERY subtle: only 5-8% brighter or darker than the fill.
- Thick border = dark grey #2A2A2A, same thickness on all four sides.
- Thin inner highlight along the top = pure white.
- NO thin white outer rim around the elements (I add it in the engine).
- No colour anywhere, pure greys only.

Sheet rules:
- Background: ONE solid flat colour pure magenta #FF00FF everywhere. No gradient, no texture, no shadow.
- Each element alone, at least 60 px of magenta between elements, nothing touching.
- NO text, NO numbers, NO letters. Empty plates.
- Straight front view, orthographic, no perspective, no drop shadow, no glow outside the border.
- All four corners of an element identical (it will be 9-sliced). Sheet at least 2048 px wide, sharp edges.

Draw exactly these, left to right, top to bottom, ONE of each shape:
Row 1: (1) empty window = header bar + body as one piece; (2) header bar alone; (3) window body plate alone.
Row 2: (4) wide button; (5) the same wide button PRESSED (inner highlight smaller, slightly darker); (6) small button (like "Buy" inside a card); (7) tab (same height as the small button, wider).
Row 3: (8) square HUD tile; (9) wide shop card (about 2:1) with the diagonal light rays; (10) square hotbar slot.
Row 4: (11) small square button (for close / plus), empty; (12) rounded pill for a currency counter; (13) long progress bar TRACK; (14) progress bar FILL, same height; (15) small round badge.
Row 5: (16) a white "X" symbol alone, with a dark grey outline, no button; (17) a white "+" symbol alone, with a dark grey outline; (18) one seamless 256x256 checker tile (two greys 6% apart); (19) one soft diagonal light-streak overlay, white.
```

После листа Claude:
1. режет его на PNG по мадженте;
2. меряет `SliceCenter`;
3. снимает с цветных листов градиенты: 7 цветов кнопок, 6 цветов карточек, 6 цветов плиток;
4. собирает тему в Studio из ImageLabel, UIGradient и UIStroke-ободка;
5. сравнивает с цветными листами.

## Решение владельца 2.12 (после теста)
Серый мастер + градиенты — **не берём** («поебень»), файлы и тест оставлены на всякий случай. Новый лист пока не делаем.
