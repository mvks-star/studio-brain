---
type: reference
tags: [reference, ui, hud, popups, upgrade-tree, ui-animation, x-post]
status: reference
updated: 2026-12-06
source: "https://x.com/KarmaIsABad/status/2127663435412349040 (1.4K просмотров)"
platform: x
---
# KarmaIsABad — «Clean The» Style UI Pack

«"CLEAN THE" STYLE UI PACK: 10+ frames, 10+ HUD, custom icons, BONUS Upgrade Tree, $19.99 / 4 999 R$». Сделан «под» игру из [[Clean The Ballpit]]. Только референс. Хаб: [[X Posts 2026-12-06]]. Второй пост автора: [[KarmaIsABad — Christmas UI Pack]].

**Что смотрели:** видео 57.4 с, 1280×720 — 3 листа 1 fps, 18 окон кропом (≈0.77–1.0 от оригинала), HUD по частям, фазы попапа «PURCHASED!» шагом 50 мс. Файлы: `03 References/files/x-posts-2026-12-06/KarmaIsABad_2127663435412349040/`.

## Кадры (с)
| Файл | Что |
|---|---|
| `01` (13.5) | HUD: слева 2×4 иконок без плашек (Shop, Classes, Quests «!», Stats, Badges «!», Gifts, Upgrades), трофеи снизу; сверху «WEEKEND BOOST x1.5 / x2» с таймерами 8h 19m; справа пасс «x2 Cash OWNED [PERMANENT]» + Invite «+25 Trophies»; центр — большая зелёная Play; в мире доска лидеров |
| `04`, `05` | Exclusive Shop: вкладки Passes / Trophies / Codes, секции «~ Gamepasses ~», «~ Starter Items ~» (Start every match with it — Forever!), «~ Trophies ~» паки |
| `06`, `07` | **PURCHASED! / CODE REDEEMED!** — затемнение, лучи, конфетти, иконка, название, «описание • OWNED», «Tap to continue» |
| `08`, `09` | **Classes = гача класса:** слева список классов с шансом % и полосой, центр — имя выпавшего, справа карточка, Slot 1 / Unlock слот 90 R$, «Spin Class FREE», 2X LUCK, Fast Rolls, Auto: Off |
| `10` | Quests: Daily / Weekly, «Daily reset in 0d 8h 20m 12s · UTC», строка: название, «Earn [0/25,000] Cash», награда трофеями, In Progress |
| `11`–`13` | Badges: «UNLOCKED 3/20», карточки с иконкой в круге, прогресс и «+N трофеев»; попап «BADGE UNLOCKED!» |
| `14` | Playtime Rewards: 6 колонок радугой 2/5/10/20/35/60 мин, таймеры |
| `15` | Daily Rewards: 7 узких колонок радугой (красный→фиолетовый), «Claim Day 1!» |
| `16` | **Upgrade Tree:** шестиугольники-узлы со связями, OWNED / цена / «?» закрытые, «!» = можно купить; «Drag to move • Scroll to zoom • TAB to close»; стек тостов «X unlocked!» |
| `17` | Saves (3 слота) + Create Game: Chapter (картинка SNOWY FOREST + стрелка), Difficulty (Easy / LOCKED), Party Size − 5 +, Back / Create |
| `18` | Settings: шаговые − 100% + вместо слайдеров |
| `19-anim-purchased-popup-50ms` | фазы попапа |

## Анимация попапа покупки (`19`)
- 0–50 мс: фон темнеет, попап появляется маленьким (~0.6) → 100–150 мс перелёт до ~1.05 и усадка в 1.0 (pop), лучи начинают вращаться, конфетти выстреливает.
- Держится, пока игрок не нажмёт («Tap to continue»).
- После нажатия 550–650 мс: попап **сжимается и улетает в купленную карточку**, затемнение уходит; карточка уже «OWNED».

## Аспекты
- Плоский «чистый» стиль: серые полупрозрачные панели со скруглением, заголовок окна — белый текст с обводкой **над** панелью без плашки, X — красный квадрат.
- Цвет = категория (пассы разными цветами), иконки 3D-клипарт крупно.
- Радужные колонки наград (daily/playtime) — один шаблон на 6–7 цветов.

## Что берём
- Попап покупки с «улётом в источник» → `roblox-ui-motion` (reveal choreography).
- Гача классов со слотами и Fast Rolls/2X Luck — пример монетизации ролла ([[Monetization Tricks]]).
- Дерево апгрейдов с панорамой/зумом (drag + scroll) — нестандартный лейаут.
- Quests Daily/Weekly с таймером сброса в UTC; Badges с наградой трофеями.
