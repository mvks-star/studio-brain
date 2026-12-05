---
type: game
tags: [game, competitor, cleaning, incremental, simulator, first-person]
status: analysed
updated: 2026-12-05
---
# Clean The Ballpit! (разбор чужой игры по видео владельца)

Формат как у [[Cast For Fish]] и [[Barber Empire]].

- Ссылка: https://www.roblox.com/games/126221718321318 (universe 10774051115)
- Разработчик: группа **Mutrix Games** (35792303, verified), владелец **mutrix**. В группе 2 139 868 участников. Разработчик пишет о себе в самой игре: «Hey, it's mutrix, the developer! I read every message», кнопка WRITE FEEDBACK.
- Жанр: Simulation → Incremental Simulator. Уборка от первого лица: собираешь шарики, продаёшь, покупаешь инструменты, открываешь следующую комнату, потом следующую карту. Сервер на 6 игроков, аватары R15.
- Цифры (games API, 05.12.2026 ~15:55 UTC):
  - **создана 31.10.2026** (в тот же день, что Barber Empire), обновлена 05.12;
  - **43 248 онлайн**;
  - **42.05M визитов за 35 дней**;
  - 512 174 фаворита;
  - лайки 21 347 / 1 949 (**~92%**).
- **Темп обновлений** (график из описания игры): за месяц вышло 12 обновлений, новая карта каждые 2–4 дня.

  | Дата | Карта / обновление (в скобках — новая механика) |
  |---|---|
  | 4.11 | The House (запуск) |
  | 5.11 | BloxMart (Lost Items) |
  | 6.11 | Fun Fair (Rares) |
  | 8.11 | Boardwalk (Pets) |
  | 10.11 | Bloxton Museum |
  | 13.11 | Starlight Cruise (Speedruns) |
  | 16.11 | Space Station |
  | 20.11 | Medieval Kingdom |
  | 24.11 | Atlantis (Swim mode) |
  | 28.11 | Neon City (Vehicles) |
  | 2.12 | Pet Accessories, Treasures & Matchmaking |
  | 5.12 | Christmas Event (5 карт, адвент-календарь, квесты, история) |

  **Каждая карта приносит новую механику.**
- Видео владельца, 03.12.2026, 171 с, 1080p30, без звука. Первые минуты игры: The House, комната Upstairs.
  - В vault: `03 References/files/clean-the-ballpit/video/gameplay_171s_720p.mp4` (ужато со 171 МБ до 25 МБ).
  - Кадры: `03 References/files/clean-the-ballpit/frames/` (34 шт., имя = секунда + экран).
  - Как смотрели: 1 кадр/с всё подряд (листы 4×4), каждую страницу меню отдельно в полном размере.

## Core loop
1. **Сбор:**
   - Вид от первого лица, рука держит инструмент («Press Alt to use the mouse»).
   - Комната завалена тысячами цветных шариков в 6 цветов (**физика**, лежат кучами).
   - Клик или удержание подбирает шарики в ведро. Счётчик снизу слева: `87/88`, при заполнении красное «FULL 88/88».
2. **Продажа:**
   - Над корзиной-ящиком висит табличка «**Sell here $0.84 / ball**».
   - «Bucket full! Click the basket!» → клик → деньги вылетают купюрами, «+$97.70».
   - Шарики можно и бросать (в статистике есть «Throws»). Пасс Auto Sell продаёт сам.
3. **Покупка инструмента:**
   - Следующий инструмент стоит в комнате **на стенде с огромной надписью**: «Ball Rake — 36 balls at once — $250», «Mini Vacuum — 280 balls a second — $900».
   - Подходишь → «E Buy $250 — You need $50.10 more».
   - Цель видна прямо в мире.
4. **Прогресс комнаты:**
   - Сверху слева: «Upstairs 2.47%» с полоской. За 2.5 мин видео дошло до 19.79%.
   - Чек-задача «☐ Clean Upstairs».
   - Убрал комнату → открывается следующая. Убрал карту → следующая карта, где **цена за шарик выше** (на картах сундуки x2 / x3 / x4) ❓.
5. **Апгрейды** (страница Upgrades):

   | Апгрейд | Уровни | Цена следующего в видео |
   |---|---|---|
   | Bag | 61 → 88 → 120 → 170 → 215 → 265 | $18 |
   | Speed | 11 → 13 → … → 18 | $23 |
   | Reach | +0 … +5 | $45 |
   | Power («Grab faster») | x1 → x1.15 … x1.8 | — |

   Рядом кнопки-офферы за R$: «Infinite Bag», «+50% speed».
6. **Инструменты** («In your room»):

   | Инструмент | Сила | Цена / где взять |
   |---|---|---|
   | Hands | — | есть сразу |
   | **Grabber Claw** | 4 balls at once | — |
   | **Big Scoop** | 24 balls at once | $20, **NEXT** |
   | Ball Rake | 36 at once | $250 |
   | Mini Vacuum | 280 balls a second | $900 |
   | Turbo Vacuum | — | на Downstairs |
   | Mega Vacuum | — | в гараже |
   | **Black Hole** | «Best tool» | только R$72 |

   Внизу страницы «your cash: $514.50».
   - **Хотбар:**
     - 1 рука, 2 клешня, 3 следующий инструмент с ценой ($20);
     - 4 — **«OFFER 2x» Cosmic Vacuum за R$20 прямо в хотбаре**: аренда платного инструмента на 5 мин.
7. Снова к пункту 1, только быстрее.

## Прогрессия и системы
- **Карта The House:** 8 комнат — Bedroom, Upstairs, Downstairs, Garage, Backyard, Front Yard, The Street… В Journal % по каждой комнате и рисунок дома карандашом.
  - «Unlock next map NOW R$56».
  - «Restart this map» — **перепрохождение карты ради спидрана**.
- **12 карт:**
  - The House → BloxMart → The Fun Fair → Sunny Bay Boardwalk → Bloxton Museum → Starlight Cruise → Space Station → Medieval Kingdom → Atlantis → Neon City → «Coming soon» («Enjoying it? Like the game!»);
  - у каждой: сундук-множитель x2…x4, звёзды, замок «Clean <прошлая> first», «Unlock now! R$56»;
  - **«Free Map Unlock in 24:56»**: следующая карта открывается бесплатно по таймеру, на HUD «FREE 26:03» с полоской. Можно ждать, можно платить.
- **Collection** (5 вкладок):

  | Вкладка | Что внутри | Деталь в видео |
  |---|---|---|
  | **Rare Balls** | 10 на карту, точка-цвет редкости (Rare, Epic, Legendary, Mythic ❓) | Tennis Ball, «Found 1 time, First: Dec 2, 2026»; «Keep cleaning — they hide in the piles»; «3x Rare Ball Luck R$10»; кнопка Odds |
  | **Lost & Found Items** | 1/8, «Dig up lost things» | — |
  | **Pets** | 0/13 met, команда из 3 слотов, силуэты с «?» | «Meet it in the House» — питомцы привязаны к картам |
  | **Minigames** | по одной на карту, «Your best score in each game» | Hoop Shot (House), Stockroom Bowling (BloxMart), Ball Toss (Fun Fair), Boardwalk Roll, Crater Shot (Museum), Deck Golf (Cruise), Zero-G Hoop (Space Station); «0 of 7 played» |
  | **Cosmetics** | эффекты продажи, 0/9 | Confetti 20, Bubble 20, Coin Burst 20, Firework 16, Splash 16, Gem Sparkle 20, Party Streamers 20, Star Burst 20, Royal Magic 20; **All sell effects R$72** |
  | **Vehicles** | Flying Robot — FREE RIDE | «It cleans as it flies! Ride to a sell spot to sell»; «Discover at Neon City» |

- **Sparkle Shop:** вторая валюта (искры ✦), набор карты 0/6 — бантик 40, кепка 100, мишка-рюкзак 250, колокольчик 700, колпак 2 200, Angel Wings 12 000. Похоже на аксессуары питомцев (обновление 2.12) ❓.
- **Leaderboards** (Global / Server / Friends):
  - Time played (топ-1 — 85h 51m);
  - Map Times (спидран);
  - Balls picked up;
  - Best Helper (помогал другим);
  - Most Stars;
  - Best Streak.
- **Stats:** balls picked up 1,305, clicks 67, throws 22, cash earned $531.50, time 6m. Столбики **«Balls by color»** («Every ball you pick up counts»).
- **Streak** — есть («A free streak Unfreeze every week» в клубе, Best Streak в лидерах), в видео не раскрыт ❓.
- **Помощники:** **Comet**, UFO-помощник (V на HUD), собирает за тебя. Аренда 10 мин 16 / x3 36 / x10 76 / навсегда 64.

## Удержание (бесплатное)
- **Стартовый буст:** на HUD подарок «1.5x Cash 4:38» с первой минуты ❓ (откуда он, в видео не видно).
- **Бесплатное открытие карты** по таймеру ~25 мин — по сути награда за время в игре, привязанная к прогрессу.
- **Map Pass на каждую карту:**
  - бесплатная дорожка: $1.90, $46.80, $194.40, $155.90, $1.8K, $2.8K…;
  - платная PASS R$72: $5.80, $281.10, 2x 10 min, $935.60, $5.6K, $17.1K;
  - **за 100% карты** — эксклюзивный эффект продажи «Golden Confetti»;
  - «+1 reward right away»;
  - тиры = прогресс по комнатам карты, а не XP.
- **Группа:** в магазине первой карточкой «Join the group — FREE — 2x Cash for 5 min», ниже «Having fun? Give us a Like!»
- **Друзья:**
  - «**Clean with friends** — Cleaning together is up to 4x faster! INVITE»;
  - кнопка INVITE на HUD с «2X»;
  - лидерборд Best Helper;
  - настройка «Help invites».
- **Коллекции** на каждой карте (редкие шарики, находки, питомцы, мини-игра) — причина перепроходить и копать кучи.
- **Спидран:** «Speedrun for top times», лидерборд Map Times.
- **Голос разработчика:**
  - What's new («The Treasure Update», NEW);
  - выбор музыки (Main theme, Reading Time, Empty Rooms, Quiet Strings);
  - «Progress auto-saves»;
  - почтовый ящик для отзывов.

## Монетизация
Цены в видео ≈ **96% от API** (VIP 72 против 75, Auto Sell 172 против 179, Big Bag 28 против 29) ❓. У Barber Empire было 80% — возможно, разные скидки Plus или региональные цены.

**Store:**
- **Best Sellers:**
  - #1 **Infinite Bag 252** («Your bag never fills up»), есть версия «**Only House 124**» — дешевле, но только на одной карте;
  - #2 **Auto Sell 172**;
  - #3 **Cosmic Vacuum 5 min 20** («2x the best tool on every map»).
- **Everything Bundle 576**, «SAVE 21%»: Infinite Bag, Auto Sell, Cosmic, Cash Boost + VIP.
- **Ballpit Club — подписка R$400 в месяц** (подписки в играх Roblox):
  - 1.5x Cash;
  - 3x Rare Ball Luck;
  - free rental every 3 days;
  - free streak Unfreeze every week;
  - Every Map Pass;
  - sell effect;
  - Club tag;
  - **Goldie the fox** (питомец только для членов клуба).
- **Постоянные товары:**

  | Товар | Что даёт | R$ |
  |---|---|---|
  | 2x Chest Luck | x1 → x2 навсегда, 4 уровня | 160 |
  | **Deal of the day** | Comet 10 min ~~16~~ → 9, «New deal in 3h» | 9 |
  | Comet навсегда | UFO-помощник; «Only House» 48 | 64 |
  | **Cash Boost Lv1** | x1 → x1.5 навсегда, 5 уровней | 56 |
  | Map Pass The House | платная дорожка пасса карты | 72 |
  | Big Bag | «Fit 176 in your bag» | 28 |
  | VIP | gold name, VIP chat tag, +10% cash, контур инструмента | 72 |
  | 2x Rare Balls | «Rare Luck Lv1» навсегда | 36 |
  | **Head Start** | «3 upgrades + 3 tools on every map»; Lv2 192 | 64 |
  | Fast Legs | Walk Speed 11 → 17 | 72 |

- **Boosts & Cash** (правая страница):

  | Товар | Цены |
  |---|---|
  | Join the group (бесплатно) | 2x cash 5 мин |
  | Comet | 10 min 16 / x3 36 / x10 76 / Forever 64 |
  | Cosmic Vacuum | 5 min 20, x3, x10 |
  | **Clean this room (Upstairs)** — пропустить комнату | 24 |
  | 2x Cash | 5 min 16 / 15 min 20 |
  | 3x Rare Ball Luck 15 min | 10 |
  | Auto Sell | 5 min 20 / Forever 172 |

- **Cash** — **паки подписаны ценой ближайших апгрейдов**:

  | Пак | Сумма и подпись | R$ |
  |---|---|---|
  | Small | +$457 «= next bag upgrade» | 20 |
  | Medium | +$2,131 «= next 2 bag upgrades» | 72 |
  | Large | +$7,612 «= your next 2 tools» | 220 |
  | Mega | +$27,404 «= next 4 bag upgrades» | 576 |

- **Unlock next map** 56, **Black Hole** (лучший инструмент) 72.
- **В интерфейсе:** оффер в слоте хотбара 4 (Cosmic Vacuum 20), Infinite Bag 20 рядом с ведром (аренда ❓), Comet 16 на кнопке V.
- **Настройка «Robux offers: Off/On»** — игрок может спрятать офферы (дружелюбно, снижает раздражение).
- **Геймпассы в API:**
  - в продаже Auto-Sell 179, VIP 75, Big Bag 29;
  - не в продаже: VIP Pass, Auto Sell Pass, Big Bag Pass, VIP/Auto Sell/Big Bag Forever, 2X Cash — следы перестроек.
  - Остальное, видимо, dev products.

## UI / стиль
- **Всё меню — одна книга-журнал:**
  - кожаная обложка со строчкой, бумажные страницы, левая страница — список, правая — деталь;
  - цветные закладки-ленточки слева: Journal / Maps / Upgrades / Collection / Leaders / Store / Map Pass / Tips, у каждой клавиша (M, U, P…);
  - вкладки сверху как картонные разделители.
- **Шрифты:**
  - заголовки — книжный антиква (Merriweather-подобный ❓);
  - пометки — **печатная машинка** («Keep cleaning — they hide in the piles»);
  - подписи к фото — **рукописный** (The House, BloxMart);
  - карты — полароиды на скотче с цепью и замком;
  - штампы «YOU ARE HERE», «HOUSE».
- **Цвета:** бумага #f3ecdd-подобная, тёмно-коричневый текст, зелёные кнопки покупки, красный круглый X, золотые выделения. Магазин — светлые карточки с пастельными плашками.
- **HUD:**
  - слева сверху комната + % + задача + буст с таймером;
  - слева STORE (P);
  - слева снизу ведро с счётчиком и «+», иконка Infinite Bag с ценой;
  - снизу хотбар 1–4 (последний — оффер);
  - справа сверху ночь/день, ⚙ (K), деньги с «+», книга (B) с «!», INVITE (H) с 2X, Comet (V) с ценой;
  - справа снизу «FREE 26:03» (карта, M).
  - Над всем подсказки по клавишам.
- **Мир:**
  - реалистично-уютный дом (дерево, ковры, обои), а шарики — мультяшные яркие;
  - контраст «уютная комната + цветной хаос»;
  - огромные 3D-надписи в мире (Sell here, названия инструментов и цены).

## Почему работает (выводы, ❓ наши)
1. **Ощущение «убираю хаос»:** физика тысяч шариков, видно, как пол очищается, процент комнаты растёт. Залипательно, как пылесос в Powerwash ❓, и отлично снимается в TikTok.
2. **Одна понятная лестница силы:** руки → клешня 4 → совок 24 → грабли 36 → пылесос 280/с. Каждый шаг ощущается сразу в разы. Следующий инструмент стоит перед глазами с ценой.
3. **Контент-машина:**
   - новая карта каждые 2–4 дня, каждая со своей механикой (находки, редкие, питомцы, спидран, плавание, транспорт);
   - на картах коллекции и мини-игры;
   - описание игры — публичный план обновлений («Like for more maps»).
4. **Таймер бесплатной карты** удерживает в игре ~25 мин и одновременно продаёт пропуск (56).
5. **Монетизация мягкая и умная:**
   - аренды по 9–20 R$ (Cosmic Vacuum, Comet, Auto Sell 5 мин);
   - «Only House» — дешёвая версия на одну карту;
   - deal of the day;
   - кэш-паки в единицах «следующий апгрейд»;
   - многоуровневые навсегда-бусты (Cash Boost Lv1–5, Chest Luck 1–4);
   - пасс на каждую карту;
   - **подписка 400/мес** с эксклюзивным питомцем;
   - офферы можно выключить в настройках.
6. **Ко-оп как ускоритель** («up to 4x faster» с друзьями) + Best Helper → вирусные инвайты.
7. **Цельный стиль «журнала»:** один экран-книга вместо десятка окон, всё на своих закладках.
8. **Рост:** 42M визитов за 5 недель, 43K онлайн, 92% лайков — крупнейшая из трёх разобранных.

## Что берём себе (идеи; игры пока не делаем — решение 5.12, [[Gamedev Priorities]])
- **В «Бэклог кита» [[Starter Kit]]:**
  - **кэш-паки «= следующий апгрейд»** (как «N часов дохода» у Barber, только по ценам);
  - **аренды** платных бустов и инструментов (5 мин / x3 / x10 / навсегда в одной строке);
  - **deal of the day** со скидкой и таймером;
  - **версия «только на этой карте»** дешевле;
  - многоуровневые навсегда-бусты;
  - **таймер бесплатного открытия** следующей зоны + платный пропуск;
  - **пасс на каждую зону** с тирами по прогрессу;
  - **подписка** (Roblox subscriptions) с эксклюзивом;
  - переключатель «Robux offers» в настройках;
  - лидерборды Global / Server / Friends + Best Helper;
  - страница Stats.
- **Мир:** следующая покупка стоит в мире на стенде с большой ценой («You need $X more»). Подходит любой игре с инструментами.
- **UI:** меню-книга с закладками — сильный приём для «уютных» игр. Референс раскладки на будущее; вид по нашему правилу всё равно Studs ([[Task Router]]).
- **Сравнение трёх разборов:**

  | Игра | Создана | Онлайн | Визиты | Лайки | Core |
  |---|---|---|---|---|---|
  | [[Cast For Fish]] | 10.11 | 8.2K | 13.4M | 94% | крутка удачи |
  | [[Barber Empire]] | 31.10 | 20.6K | 23.8M | 74% | мини-игра на навык |
  | **Clean The Ballpit** | 31.10 | 43K | 42M | 92% | «убери хаос» + лестница инструментов + новая карта каждые 2–4 дня |

  Общее у всех трёх: цель всегда на экране, кэш-паки привязаны к прогрессу игрока, бусты-аренды на минуты, пасс, коллекция/индекс, группа = бесплатный буст.

## Источники
- Видео владельца 03.12.2026 (`2026-12-03 20-29-41.mp4`, Telegram), 171 с; кадры и ужатая копия в vault.
- Roblox API 05.12.2026 ~15:55 UTC:
  - `games.roblox.com/v1/games?universeIds=10774051115`;
  - `games/votes`;
  - `groups.roblox.com/v1/groups/35792303`;
  - `apis.roblox.com/game-passes/v1/universes/10774051115/game-passes`;
  - omni-search «clean the ballpit» (описание с графиком обновлений).

Связано: [[Home]], [[Cast For Fish]], [[Barber Empire]], [[Monetization Tricks]], [[Starter Kit]]
