---
type: workflow
tags: [ui, workflow, test, 9-slice]
status: active
updated: 2026-12-01
---
# Тест: UI из нарезанных картинок (1.12)

Пункт из [[Gamedev Priorities]] (1.12): вместо градиентов и обводок кодом — элементы картинками + 9-slice. Цель теста — убедиться, что это реально работает до того, как менять скилл `roblox-ui-designer`.

Референсы (из скилла, `roblox-ui-designer/reference/refs/`): Brickpop — `C-15-1` Playtime Rewards, `C-15-2` Limited Offer, `C-15-3` Are you sure?, `C-15-4` Troll Players shop; Candybox — `C-28-1` Store + HUD. Отправлены владельцу 1.12.

## Шаги
1. **Владелец:** в ChatGPT/Gemini по каждому референсу — лист элементов на прозрачном фоне (промпт ниже).
2. **Claude:** режет лист на отдельные PNG, меряет углы для 9-slice (SliceCenter) у каждого элемента, проверяет края (нет ли ореола, ровные ли углы).
3. **Владелец:** загружает PNG в Roblox (Asset Manager, массовый импорт) и даёт id. Claude не загружает.
4. **Claude:** тема-картинка в UIKit (ImageLabel/ImageButton, `ScaleType = Slice`, `SliceCenter`, `SliceScale`; текст и цифры — живые TextLabel). Собирает 2 окна Brickpop: «Are you sure?» (простое) и «Playtime Rewards» (карточки) в Ragdoll Sledding.
5. **Проверка:** три панели «референс | наше | наложение», ПК и телефон, время сборки против старого способа. Вердикт владельца → правило в скилл.

## Что просить у ИИ (на каждый референс)
- Каждый элемент отдельно, с промежутком ≥ 32 px: окно/подложка, шапка (каждого цвета), кнопки (зелёная, красная, фиолетовая, синяя), карточка (обычная, золотая, закрытая), кнопка X, вкладка (активная, неактивная), внутренняя полоса, ценник, значок уведомления, иконки.
- **Без текста** на кнопках и шапках (текст ставим в Roblox).
- Вид строго спереди, без перспективы и тени вне элемента; углы одинаковые (иначе 9-slice ломается).
- PNG с прозрачным фоном, крупно (окно ~1024 px по ширине).

## Промпт (английский — картинко-ИИ понимают его лучше)
> Cut this game UI into a sprite sheet of separate elements on a transparent background (PNG). Keep the exact style: colours, gradients, borders, highlights, stud texture. One element per slot with at least 32 px gap: window panel, header bar (each colour), buttons (green, red, magenta, blue), cards (normal, gold, locked), close X button, tabs (active, inactive), inner strip, price tag, notification badge, icons. Remove all text and numbers from buttons, headers and cards (leave them empty). Flat front view, no perspective, no drop shadow outside the element, same corner size on all four corners. Large size, crisp edges, no halo.
