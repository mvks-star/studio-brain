---
type: reference
tags: [reference, ui, hud, studs, admin, season-pass, x-post]
status: reference
updated: 2026-12-06
source: "https://x.com/RoAssetsRBLX/status/2127156222067364109 (8.1K просмотров, 159 лайков)"
platform: x
---
# RoAssets — Cheap UI Pack + Admin Panel

«12+ Editable Frames, 10+ HUD, BONUS Admin panel». Только референс. Хаб: [[X Posts 2026-12-06]]. Структура HUD почти 1:1 с [[WaynePacks — Ultimate Stud UI Kit]] (тот же шаблон рынка: вкладки Shop/Home/Upgrades, Friend Boost, +5/+15/+50 Levels, таймеры бустов).

**Что смотрели:** видео 88 с, 1280×720 — 4 листа 1 fps, каждое окно вырезано из центра в натуральную величину (≈1.0), HUD по частям. Файлы: `03 References/files/x-posts-2026-12-06/RoAssetsRBLX_2127156222067364109/`.

## Кадры (с)
| Файл | Что |
|---|---|
| `01`–`05` | HUD: левая сетка 2×3 (Store, Pass, Rebirth с «!», Index, Codes, Daily), справа Spin «70x» с бейджем, Starter Pack, X2 Money / X2 Luck, красная «FREE!»; низ: $ + «+», Friend Boost, xN Multiplier, Level-полоса, 3 кнопки уровней, таймеры бустов |
| `06` Store (1.5) | крейт + пассы карточками: шапка-цвет, описание, **кнопка Gift (фиолетовый квадрат) + цена** |
| `07`, `18` Store (3, 47.5) | Money Packs 2×2 + большая «Best Value! Money Hoard +300k +50%» |
| `08` Send a Gift (6) | поп-ап поверх магазина: «Gifting: VIP», поиск игрока, «Nobody else is in this server» |
| `09` Shop (10.5) | крейты списком: редкость цветом, «2x available», цена R$ + цена $; «Out of stock!», «New stock in 02:17», кнопка Restock |
| `10` Upgrades (15.5) | **дерево апгрейдов из шестиугольников** на жёлтом фоне + конфетти, «Money Boost Lv. 3/20!» |
| `11` Season Pass (21.5) | 2 дорожки FREE / PREMIUM по уровням 6–10, галочки, Lvl 100 + XP, SKIP / CLAIM, «Premium Pass» в шапке |
| `12` Rebirth (25.5) | «Rebirth 5 X3.5 → Rebirth 6 X4», Requirements + полоса, «Rebirth OR Skip (keep your stats)» |
| `13` Index (29.5) | сетка с силуэтами «???», доход «+1/s», справа вкладки [RARITY/MUTATION] |
| `14` Codes (34.5) | поле ввода с фиолетовой рамкой, жёлтый Redeem, «Invalid Code» красным |
| `15` Daily (40) | Day 1–6 разноцветные + Day 7 радужный с «OP», CLAIM ALL, таймер на Day 3 |
| `16` Free Reward (42) | 1. Like the game 2. Join the group → Claim |
| `17` Store (44.5) | Limited крейт: шансы 65/25/6.99/…/0.01 %, **тултип при наведении** «Name 6.99% chance» |
| `19` Settings (53.5) | слайдеры Music/SFX со звездой-ползунком и %, Low Graphics ON, FOV − 70 + |
| `20`–`22` Admin Panel | вкладки Disguise / Teleport / Announce / Items / Polls / Fun / Admin; Items: Me/Everyone/Player, выдать валюту/пассы; Polls: варианты, 30s/1m/2m/5m, Start/End; **живой виджет опроса справа у всех игроков** |
| `23` (83.5) | стек тостов по центру сверху («…works. (x3)»), ProximityPrompt «E Hold» |

## Аспекты
- **Тосты-ошибки** сверху тёмной полосой с красным текстом и счётчиком повторов «(x3)» вместо спама.
- Шапки окон — цвет раздела + «водяной знак» иконки раздела справа в шапке (полупрозрачная большая иконка).
- Тело окна — тёмная шахматка (checker) вместо студов; карточки — светлые со студами.
- Gift-кнопка рядом с каждой ценой — как у [[ina_ui_inu — Cannons Game UI (коммишн)]] → это уже стандарт.

## Что берём
- Магазин с **Restock-таймером** и «2x available» (FOMO) — идея для [[Monetization Tricks]].
- Season Pass 2 дорожки — экран для кита (бэклог [[Starter Kit]]).
- Дерево апгрейдов шестиугольниками — нестандартный лейаут для Upgrades.
- Админ-панель с опросами для всех серверов — для live-ops ([[Live Ops (ConfigService)]]).
- Счётчик повторов в тостах «(xN)».
