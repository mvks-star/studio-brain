---
type: reference
tags: [reference, ui, simulator, rebirth, rewards, juice]
status: reference
updated: 2026-11-25
source: "Пост X-15 @QenZyDev Evolution UI Pack (https://x.com/QenZyDev/status/2123100801270943796), скрины выбрал и пояснил владелец 25.11"
platform: x
---
# X-15 Evolution UI (QenZy)

Платный пак, только референс. 8 скринов: `03 References/files/ui/x15-qenzy-2026-11-25/`. Пост в [[X Inbox — 2026-11-23]]. Правила → `rstudio-skills/roblox-ui-designer/reference/ux-patterns.md`, пункты для кита → [[Starter Kit]] (бэклог).

## 1. HUD симулятора: шкала + автокликеры + паки (`01-sim-power-bar-autoclickers.png`) — только симуляторы
![[01-sim-power-bar-autoclickers.png]]
- Сверху маленьким: иконка + «1.4M Power» (главная валюта).
- Полоса уровня: «Level 6» слева, синее заполнение, «195/734» справа.
- Справа от полосы два автокликера: **OP Auto Clicker** (платный, зелёная кнопка ON) и **FREE Auto Clicker** (бесплатный, красная OFF); у каждого иконка курсора.
- Под полосой 3 кнопки-пака за Robux: «+10K Power» (синяя), «+250K Power» (розовая), «+10M Power» (радужная) — цена в зелёном бейдже Robux в правом верхнем углу кнопки. Дают преимущество сразу.

## 2. Всплывающие «+N» (`02-floating-plus-numbers.png`) — та самая «сочность»
![[02-floating-plus-numbers.png]]
- На каждое получение — своя строка «иконка + +250K», они **накладываются стопкой** и уезжают вверх, мелкий «+85» отдельно. Видно, что награды сыплются часто.

## 3. Стартер-пак на HUD (`03-starter-pack-hud.png`)
![[03-starter-pack-hud.png]]
- Маленький: заголовок «Starter Pack», куча иконок наград, снизу «Only ⬡29».
- Владелец: показывать на экране первые ~30 мин / 1 ч / 24 ч игры игрока, потом с главного экрана убрать — в магазине остаётся. Срок — решить при реализации.

## 4. Дешёвые пассы симулятора (`04-cheap-sim-passes.png`) — только симуляторы
![[04-cheap-sim-passes.png]]
- Две кнопки друг под другом: сверху «Only ⬡2» / «Only ⬡3», на кнопке «2x Power», «x1.5 Money». Большое преимущество за очень дешёвую цену. Радужный цвет — опционально.

## 5. Friend Boost минималистичный (`05-friend-boost.png`)
![[05-friend-boost.png]]
- Тёмная плашка: **иконка обязательна** (зелёный человечек) + «Friend Boost: +15%». Коротко и понятно.

## 6. Ребёрт (`06-rebirth.webp`) — для бэклога «Ребёрты»
![[06-rebirth.webp]]
- Красная шапка «Rebirth».
- Две колонки **Before → After** со стрелками: «x4K Power → x8K Power» (оранжевые), «x16 Money → x16 Money» (зелёные) — игрок видит свои множители сейчас и после.
- **Предупреждение** красным: «Rebirthing only resets your Level & Power!» — что потеряется и что останется, чтобы игрок не переживал.
- Полоса прогресса «Level 1/20» — сколько до ребёрта.
- Кнопки: зелёная **Rebirth** и фиолетовая **Skip** (Robux, бейдж «19») — пропустить ожидание.

## 7. Награда за группу с шагами (`07-group-rewards-steps.webp`) — опционально
![[07-group-rewards-steps.webp]]
- Розовая шапка. Слева карточка «Group Gift» (радужный текст), подарок, «Limited!».
- Справа «FREE REWARD!», строка «Join the group and like the game to claim this reward!», **две плашки-шага** «1. Join the Group!» / «2. Like the Game!», жёлтая кнопка «CLAIMED».
- Сравнить с [[X-01 Stud UI Pack (dropzse)]] (там одна строка). Как показывать шаги — по-разному, тестово.

## 8. Забранная награда (`08-playtime-rewards-claimed.webp`)
![[08-playtime-rewards-claimed.webp]]
- Playtime Rewards: сетка 4×2, подарки на синем санрее, «+5» и таймер «7m 25s».
- **Забранная = затемнена + большая зелёная галочка + «Claimed».** Иконку галочки владелец даст позже.

## Выводы
- Пост закрыт 25.11.
