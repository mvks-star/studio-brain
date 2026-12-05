---
type: game
tags: [game, competitor, barbershop, tycoon, simulator, minigame]
status: analysed
updated: 2026-12-05
---
# Barber Empire (разбор чужой игры по видео владельца)

Разбор в том же формате, что [[Cast For Fish]].

- Ссылка: https://www.roblox.com/games/129516203408961/Barber-Empire (universe 10773971368)
- Разработчик: группа **had to get bro right** (406621119, verified), владелец **Indigo_UPS**. В группе 1 241 723 участника. Описание игры обещает «+10% cash» за вступление.
- Жанр: Simulation → Tycoon. Ремесленный симулятор: стрижка — это мини-игра, вокруг неё тайкун. Сервер на 8 игроков, аватары принудительно R15 (MorphToR15).
- Цифры (games API, 05.12.2026 ~15:40 UTC):
  - **создана 31.10.2026**, обновлена 04.12;
  - **20 593 онлайн**;
  - **23.78M визитов за 35 дней**;
  - **1 211 980 фаворитов**;
  - лайки 7 503 / 2 627 (**~74%**, у Fish было 94%).
- Сделана ли с ИИ — неизвестно ❓.
- Видео владельца, 03.12.2026, 192 с, 1080p30, без звука (−91 dB). Записано с аккаунта владельца (`exotusizm`): это его первый день, DAY 2/7.
  - В vault: `03 References/files/barber-empire/video/gameplay_192s_720p.mp4` (ужато с 192 МБ до 18 МБ).
  - Кадры по экранам: `03 References/files/barber-empire/frames/` (47 шт., имя = секунда + экран).
  - Как смотрели: 1 кадр/с всё подряд (листы 4×4), каждое окно отдельно в полном размере ради текста и цифр.

## Core loop (одна стрижка ≈ 75 с в видео)
1. **Очередь:**
   - Клиенты сидят в зоне ожидания с репликами над головой («Nice shop.», «My turn!»).
   - На части клиентов висят черты, например «IN A HURRY — Can't wait for…».
   - Строка внизу HUD: «4 waiting — press E by a customer to call them».
   - Пасс Auto Call сажает клиентов в кресло сам.
2. **E «Call to chair»:**
   - Внизу появляется строка «Hana is heading to your chair…».
   - **Кат-камера «● REC · BEFORE»**: персонаж снимает клиента на телефон (видео «до»).
3. **Режим стрижки** (своя камера и свой HUD):
   - **Слева карточка заказа:**
     - «HANA'S ORDER — Scissor Trim»;
     - картинка цели «THIS IS WHAT I WANT»;
     - реплика клиента: «Hey! Can I get a trim with the SCISSORS — keep it long, just take a bit off the ends?»;
     - кнопки **DONE!** и **QUIT**.
   - **Подсказки:**
     - баннер сверху: «Hana wants a SCISSOR TRIM — use the SCISSORS (4)!»;
     - NPC-наставник **SAL — Master Barber** в облачке объясняет инструмент;
     - внизу строка-подсказка по выбранному инструменту.
   - **Панель инструментов 1–6:** Clippers, Trimmer, Razor, Scissors, Sponge, Dye. Dye заперт, открывается пассом Hair Dye.
   - **Справа:**
     - **AUTO CUT — FREE TRY!**;
     - параметр инструмента: «SMALLER = SHORTER HAIR / LEAVE 25 MM» у машинки, «EACH SNIP TAKES OFF / CUT 5 MM» у ножниц (Q − / + E);
     - BRUSH SIZE 100% (Z/C);
     - **MIRROR** (замок, пасс Mirror);
     - Undo (U);
     - BLEND off (или держать Shift).
   - **Управление** (строка сверху): `LMB cut | RMB/WASD turn | Wheel zoom | Q E guard | Z C size | F blend | U undo | Enter done`.
   - **Волосы «настоящие»:**
     - стригутся по прядям (в описании: «Cut REAL hair, strand by strand»);
     - срезанное падает на пол;
     - камеру можно вращать, есть вид сверху (кадр 128 с).
   - Во время стрижки сверху тост: «A PRODUCT DROP LANDED NEARBY — FOLLOW THE GOLDEN LIGHT!»
4. **DONE → оценка:**
   - эмоция клиента (злой значок) и огромное «**+$20**» с монетами и пачками денег;
   - звёзды 1/5 и «**YIKES!**»;
   - причина: «They wanted a bit TRIMMED OFF | Clean shop!»;
   - «Paid $20»;
   - **разбор множителей:** RUSTY SCISSORS no bonus · YOUR SHOP x1.25 · RUSH HOUR tips x1.5 · ROBLOX PLUS x1.2;
   - совет: «Snip the long hair with the SCISSORS (4) next time».
   - Затем кат-камера «● REC · AFTER».
5. **Видео для «ClipTok»** (экран-телефон):
   - «EDITING YOUR VIDEO… **SPIN FOR MORE VIEWS!**» — колесо x1.1 / x1.2 / x1.3 / x1.5 / x2 / x3 / **VIRAL!** (выпало x1.2 VIEWS);
   - затем само видео с плашкой BEFORE, подписью «Hana asked for a scissor trim.», ником `@exotusizm.barbers` и автоподписью «I might have messed up».
   - **Карточка YOUR VIDEO:**

     | Строка | Что показывает |
     |---|---|
     | ★☆☆☆☆ | «better cuts get more views» |
     | GLOW-UP 1% | «how much better the after looks» |
     | PEOPLE LOVE A FAIL | «lots of views — few new followers» |
     | +$20 | «this haircut's cash» |
     | +60 XP | «20 / 300 XP to SHOP OWNER» |

   - **POST IT / DISCARD.**
   - Сбоку оффер «**2X CASH! +$20 MORE — R$5**»: микропокупка на каждую стрижку.
6. **После:**
   - волосы на полу → промпт «Sweep the floor — Grab broom»; чистота влияет на оценку («Clean shop!»), подметальщиков можно нанять;
   - **TIP JAR** у входа копит чаевые, за ними надо идти (пасс Auto Tips).
7. Деньги уходят на постройку, инструменты, персонал и средства → оценка и доход растут → следующий клиент.

## Прогрессия и системы
- **Валюты и статы:**
  - деньги ($);
  - **Followers**: из видео, «+1000 FOLLOWERS» продаётся;
  - XP → **ранги-титулы** (Rookie Barber → … → Shop Owner на 300 XP ❓). Тост «RANK UP! ROOKIE BARBER — +$120 — new title to wear!»;
  - **Shop rating**: 5 звёзд, у новой лавки «NEW»;
  - **Day 2/7** с сундуком прямо на HUD.
- **Build Your Shop** (вкладки Build Shop / Skill Tree / Paint):
  - **Уровень 1 «The Corner Shop»**, 9 предметов по очереди:
    1. Sign & Poles $80 («Two turning poles, lamps and your name in lights»);
    2. Potted Plants $95;
    3. Striped Awnings $104;
    4. Posters $115;
    5. Coat Rack & Magazines $126;
    6. …(ещё 4 предмета, в видео не видны).
  - **Каждый предмет даёт +12% cash, весь уровень — ALL EARNINGS x3.** SHOP CASH x1.00 → x1.12 → x1.25.
  - **BUY LEVEL за R$32.**
  - После покупки камера вылетает наружу и показывает новый предмет: «SIGN & POLES BUILT! +12% CASH», искры. Потом камера возвращается внутрь.
  - Пока денег хватает, на HUD подсказка «YOU CAN AFFORD — BUILD THE SIGN & POLES».
  - **11 уровней лавки** (видно по условиям открытия инструментов):

    | Ур. | Что строится |
    |---|---|
    | 2 | Back Room Extension |
    | 3 | Second Floor |
    | 4 | Neon Nights |
    | 5 | Street Patio |
    | 6 | Rooftop Lounge |
    | 7 | Red Carpet |
    | 8 | Gold Supercar |
    | 9 | Giant Billboard |
    | 10 | Helipad |
    | 11 | Golden Empire |

  - Paint: отделка лавки, пасс Paint Pro добавляет GOLD и CHROME.
- **Tool Shop:**
  - 5 инструментов × 5 тиров (Rusty / Rookie / Pro / Elite / Master). Тиры выше второго открывает только **уровень лавки**: инструменты привязаны к постройке.

    | Инструмент | Множители по тирам | Открытие |
    |---|---|---|
    | Clippers | x1.3 / x1.75 / x2.4 / x3.3 | Rookie за $152, дальше Shop Lv 3/6/9 |
    | Razor | x1.08 / x1.16 / x1.25 / x1.35 | Lv 2/4/7/10 |
    | Sponge | x1.05 / x1.1 / x1.15 / x1.2 | Lv 2/5/8/11 |

  - Trimmer и Scissors в видео не раскрывали.
  - Надпись «A CUT WITH EVERY TOOL: x1.00 CASH» — множители всех инструментов, похоже, перемножаются ❓.
  - Красные бейджи «1» на вкладках = можно купить.
  - **Products** — расходники, «put one on after a cut»; «the right one: a perfect finish (+20%)»:

    | Средство | Цена | Бонус | Под какие стрижки |
    |---|---|---|---|
    | Hair Wax | 10 uses $35 | +15% cash, +20% video views | Buzz Cut, Crew Cut, Number 2 Buzz, Scissor Trim, Shape-Up, Short Back & Sides |
    | Hold Spray | 10 uses $30 | +10% cash, +50% views | High Top Fade, Low Fade + Twists, Mohawk, Sponge Twists, Taper |
    | Beard Oil | открывается на Shop Lv 2 | +25% / +25% | Beard Trim, Short Beard, Stubble |
    | Aftershave | — | — | в видео обрезано |

- **Your Staff:**
  - **Barbers:**
    - 0/2 станции, HIRE $250;
    - «While you're away: +$0 (up to 8h)» — оффлайн-доход;
    - **VIP Barber LV10 Master за R$32**: «fastest cuts and the most cash — from day one»;
    - в лавке пустая станция «BARBER STATION — Hire a barber (E)».
  - **Sweepers:** 0/1, $1,280. «They sweep up the hair round every chair — a clean floor means happier customers». Остальные слоты: «BIGGER SHOP».
  - **Your Chair:** вкладку не открывали.
- **Index:** Haircuts / Beards / Guests, сверху «INDEX — 0 GOLD».
  - Правило: «Every cut of 3 stars or more counts. Medals make that cut pay more — for good».
  - Bronze за 5 хороших стрижек каждого вида: Buzz Cut, Number 2 Buzz, Crew Cut, Short Back & Sides, Taper, Scissor Trim и т.д.
  - Индекс = **постоянный множитель за мастерство**.
- **Quests** (5 вкладок):
  - **Evening/Morning:** новый набор каждые 12 ч, 3 задания по $200 (Use 3 finishing products, Serve 1 VIP, Do 3 Buzz Cut cuts). Сундук за все три: $400 + 10 мин 2x cash.
  - **Weekly:** 3 × $1,200 (Reach a streak of 15, Earn $12,000, Use 40 finishing products). Сундук $2,400 + 30 мин 2x. Таймер 77h 33m.
  - **Awards:** многоступенчатые ачивки по 5 звёзд (Barber: 1/10 haircuts → $200 + титул «Rookie Barber»; Perfectionist: five-star cuts; On Fire: best streak; High Society…).
  - **Titles:** «Wear a title over your head — earn more in AWARDS» (Rookie Barber, Fresh Fader, Clipper Pro, Master Barber, Barber Legend, Perfectionist, Flawless…). Кнопки ON / WEAR / LOCKED.
  - **Pass:** Season 2, 29 дней, 30 тиров, 400 XP на тир. Бесплатная дорожка: $120, 3 products, 2x cash 5 мин… Premium: 3x cash, 10 products, $480, **Celebrity**… Кнопка GET PREMIUM.
- **Стрик:** «Reach a streak of 15». Пятизвёздочные стрижки подряд ❓. Стрик можно купить-защитить (Save Streak).
- **Особые клиенты** (из описания): celebrities, critics, big tippers, редкие с **светящейся аурой**. VIP-клиенты отдельно.
- **Серверные события:**
  - **Rush Hour**: таймер справа снизу «+50% RUSH», tips x1.5;
  - **Product drop**: золотой луч на улице, «FREE PRODUCTS!» — бесплатные средства, бегом к лучу.
- **Ко-оп с другом** (из описания, в видео нет).

## Удержание (бесплатное)
- **Getting Started 1/10:** туториал-квест сверху по центру с денежной наградой ($50, $80): «Build the Sign & Poles — CLICK HERE TO BUILD — $80», «Get a 5-star haircut — Match the picture — every part of it».
- **Daily Rewards (7 дней):**
  - $200 → $320 → 2x cash 15 мин → $480 → 5 products → $720 → **Day 7 BIG REWARD** (сундук: $1,200 + 2x cash 30 мин + 5 products);
  - «COME BACK TOMORROW / NEXT REWARD IN 5h 34m / 2 DAYS IN A ROW — DON'T BREAK YOUR STREAK!»;
  - на HUD «DAY 2/7» с кружками.
- **Playtime Rewards:**
  - 5 / 10 / 20 / 35 / 50 / 65 мин;
  - **MEGA REWARD за 1h30m**: $9,600, 2x cash 1 час, 20 products, **Celebrity Guest**, титул «Dedicated Barber»;
  - «Every gift starts again tomorrow»;
  - на HUD кнопка-подарок с таймером 4:34.
- **Оффлайн:** нанятые барберы зарабатывают до 8 ч (пасс 24H Offline — до 24 ч).
- **Roblox Events:** попап «Join Event — **Santa Comes to Town**, Sat Dec 05 6:00 PM» с артом «SANTA ARRIVES» и кнопкой Notify me. Это нативные события Roblox с RSVP.
- **Группа:**
  - промпт «Join had to get bro right — Join Community / Not Now»;
  - сундук **Group Gift** у лавки: «$5,000 + 2X CASH»;
  - на HUD кнопка JOIN;
  - описание: +10% cash за группу.
- **Лайк:** табличка у входа «Enjoy the game? Like it on Roblox. **$5000 cash + x2 Cash**», рядом подарок.
- **Лайки лавок:** стенд «YOUR SHOP'S LIKES» — игроки лайкают чужие лавки.
- **Invite Friends:** нативное окно приглашения, на HUD INVITE.
- **Своя лавка на улице:**
  - вывеска «exotusizm's Barbershop», табличка «Your sign — Rename Shop (E)»;
  - звёзды рейтинга над лавкой;
  - у соседей видно их чаевые (Tip Jar $9.31M) — социальное сравнение.

## Монетизация
Цены в видео ≈ **80% от цен в API**. У владельца Roblox Plus: подписчик с 3-го месяца получает −20%, и игра показывает цену конкретного игрока через `GetProductInfoAsync`. Так и советует [[Monetization Tricks]]: «не хардкодить цены».

**Геймпассы (API, полная цена, 18 шт.):**

| Пасс | R$ | Что даёт |
|---|---|---|
| Everything | 399 | все пассы, кроме Barber Pass. В игре: «All 17 passes, worth R$968 one by one», за 320 |
| VIP | 149 | VIP-клиенты приходят вдвое чаще и платят +25% |
| Barber Pass | 149 | премиум-дорожка пасса |
| 2x Cash | 99 | x2 со стрижек и барберов |
| Golden Tools | 99 | золотые инструменты + 10% cash |
| +1 Barber | 79 | ещё одна станция |
| Shop Pet | 79 | щенок в лавке, +5% чаевых |
| 2x Followers | 79 | x2 просмотры и фолловеры ClipTok |
| Speedy Barbers | 69 | барберы стригут на 50% быстрее |
| Lucky Guests | 59 | особые гости вдвое чаще |
| Hair Dye | 49 | инструмент Dye, видно в видео |
| Mirror | 49 | стрижка зеркалится на другую сторону |
| Paint Pro | 49 | все отделки + GOLD/CHROME |
| Auto Tips | 49 | чаевые сразу в кэш |
| Pro Products | 49 | средства на 50% сильнее |
| 24H Offline | 49 | оффлайн 24 ч вместо 8 |
| 2x Daily | 49 | x2 дейлик и плейтайм |
| Auto Call | 39 | клиенты идут в кресло сами |

**Магазин SHOP** (цены как в видео, со скидкой Plus):
- **Шапка:**
  - «FIRST PURCHASE BONUS +1 HOUR OF 2X CASH»;
  - тикер «GROUP REWARDS IS ON NOW! OF 2X CASH».
- **Вкладки справа:** Featured / Passes / Boosts / Cash / Skips.
- **Featured:**
  - **Starter Pack 24** (NEW PLAYERS, таймер «ENDS IN 1d 16h»): 1 h 2x cash, 25 products, титул «The ROOKIE BOSS»;
  - Most Popular: 2X Cash 80, VIP 120 (STATUS), Cash Vault 160 (BEST VALUE), Money Rain 64 (WHOLE SERVER).
- **Passes:**
  - Everything 320 (BEST VALUE);
  - **Salon Manager 80 «3 IN 1»**: барберы на 50% быстрее + чаевые сразу в кэш + 24 ч оффлайн. Бандл из 3 пассов;
  - дальше POPULAR и STATUS (VIP: «VIP customers walk in…»).
- **Boosts:**
  - **Mega Boost**: triple cash на 15 минут, «from everything you earn», цену не видно;
  - **Lucky Hour 40** (WHOLE SERVER): «Double luck for everyone for 15 minutes — they'll see it was you!»;
  - денежный буст на сервер (WHOLE SERVER): «Double cash for everyone for 15 minutes — they'll see it was you!»
- **Cash — паки привязаны к доходу игрока** (подписи «a whole day / 4 hours of your earnings»):

  | Пак | Сумма | R$ |
  |---|---|---|
  | Cash Vault | +$57,600, «A whole day of your earnings» | 160 |
  | Cash Crate | +$9,600, «4 hours of your earnings» | 64 |
  | Cash Pouch | +$600 | — |
  | Cash Bag | +$2,400 | — |

- **Skips** («Skip the wait»):

  | Товар | Что делает | R$ |
  |---|---|---|
  | Claim All | все подарки плейтайма | 24 |
  | Get It Now | завтрашний дейлик сегодня | 16 |
  | Skip Tier | тир пасса | 12 |
  | Quest Done | ближайший квест | 12 |
  | New Quest | заменить самый трудный | 9 |
  | Save Streak | щит стрика | 12 |
  | Pick a Trait | выбрать черту барбера | 12 |

- **Вне магазина:**
  - BUY LEVEL лавки 32;
  - VIP Barber 32;
  - **2X CASH за стрижку R$5** на экране видео;
  - AUTO CUT «free try»;
  - офферы справа на HUD: VIP 120, Salon Manager 80, ×1.5 cash (цена 9, похоже со скидкой) ❓, Auto Tips 40, «+1000 Followers 24», «ALL GAMEPASSES» (BEST VALUE).
- **Roblox Plus — и бонус внутри игры:** «Roblox Plus: +20% cash on every haircut and every barber». Множитель ROBLOX PLUS x1.2 в разборе оплаты, кнопка «+20% PLUS» на HUD.

## UI / стиль
- **Окна** (Daily, Tool Shop, Staff, Build, Index, Quests, Playtime):
  - светло-серое тело, чёрная обводка;
  - сверху **полоса «барбер-шест»** (красно-бело-синие диагонали) — тема игры прямо в рамке;
  - цветная шапка: красная (Daily, Tool Shop), синяя (Staff, Quests, Build), золотая (Index), фиолетовая (Playtime);
  - большая 3D-иконка залезает на шапку слева;
  - красный квадратный X.
- **Вкладки:** серые, активная залита цветом шапки, красный кружок-счётчик.
- **Кнопки:** зелёная «купить/claim», тёмно-синяя-серая «недоступно», жёлтая «EQUIPPED/ON».
- **Карточки** белые со скруглением, награды — 3D-иконки (деньги, огонь = 2x cash, баночка = products, сундук).
- **Магазин** в другом стиле:
  - фиолетовое окно, золотой заголовок SHOP с подзаголовком-слоганом;
  - вертикальные вкладки справа;
  - яркие карточки-градиенты с ленточками-ярлыками (NEW PLAYERS, MOST POPULAR, BEST VALUE, STATUS, WHOLE SERVER, 3 IN 1, POPULAR);
  - крупные AI-иконки с текстом внутри (STARTER PACK, CASH VAULT, MEGA BOOST).
- **HUD:**
  - слева сетка 2×3 больших иконок с подписями: Tools (зелёная стрелка = есть апгрейд), Shop, Build («!»), Staff, Index, подарок с таймером;
  - справа сверху тёмные пилюли Quests / Daily / ⚙ в стиле топбара Roblox;
  - сверху по центру туториал-квест и Day 2/7;
  - слева снизу фолловеры, $, звёзды рейтинга;
  - снизу по центру статус-строка;
  - справа снизу Join / Plus / Invite и таймер Rush;
  - справа колонка офферов.
- **Мир:**
  - Lego/stud-стиль, пастельный город;
  - шахматный пол, красные кресла;
  - улица из лавок игроков.
- **Сок:**
  - кат-камеры REC before/after;
  - облёт камеры на постройку;
  - «BUILT!» с искрами;
  - большие «+$20» с летящими монетами;
  - «YIKES!»;
  - колесо просмотров;
  - тосты сверху.

## Почему работает (выводы, ❓ наши)
1. **Сама стрижка — залипательная мини-игра на навык:** «настоящие» волосы, режется прядями. Это ASMR и контент для TikTok одновременно. Каждый клиент — новая задача («match the picture»).
2. **Встроенный «ClipTok»** повторяет то, что игроки делают в жизни. Колесо «SPIN FOR MORE VIEWS / VIRAL!» — маленькая крутка после каждой стрижки. Провал не наказывается: **«PEOPLE LOVE A FAIL»**, даже плохая стрижка даёт просмотры.
3. **Разбор оплаты по множителям** показывает игроку, за что ему платят и что улучшить (инструмент, лавка, Plus, rush) — прогрессия видна прямо в момент награды.
4. **Тайкун через декор:** каждый предмет +12%, уровень x3. Инструменты открываются уровнем лавки — одна понятная лестница.
5. **Монетизация масштабируется с игроком:**
   - кэш-паки = «N часов твоего дохода»;
   - микропокупка R$5 на каждую стрижку;
   - бусты на весь сервер «they'll see it was you»;
   - скипы ожидания по 9–24 R$;
   - бандлы пассов (Everything, 3-in-1);
   - цены и бонус под Roblox Plus.
6. **Тот же набор удержания, что у Cast For Fish:** дейлик 7 дней + плейтайм с мега-наградой + квесты 12 ч / неделя + сезонный пасс + индекс с постоянными бонусами + оффлайн. Плюс ачивки с титулами над головой — статус виден другим.
7. **Соц-слой:** лавки на одной улице, лайки лавок, видны чужие чаевые, группа (1.24M) с подарком, лайк за награду, нативные Roblox Events (Санта 5.12).
8. **Онбординг:**
   - Getting Started 1/10 с деньгами;
   - наставник SAL;
   - баннер «use the SCISSORS (4)!»;
   - подсказка к каждому инструменту;
   - «YOU CAN AFFORD → BUILD»;
   - AUTO CUT free try.
9. **Скорость:** 23.8M визитов за 5 недель, 20.6K онлайн, 1.2M фаворитов. Лайков 74% — заметно меньше, чем у Fish (94%) ❓ (возможно, мини-игру трудно освоить).

## Что берём себе (идеи; игры пока не делаем — решение 5.12, [[Gamedev Priorities]])
- **Уже есть в ките:**
  - Daily (7 дней, стрик);
  - Playtime;
  - Quests;
  - Social (группа, инвайт, RSVP событий — ровно как их попап Santa);
  - Shop / пассы / dev products;
  - Admin;
  - Rounds.
- **Нет в ките, кандидаты в «Бэклог кита» [[Starter Kit]]:**
  - **разбор оплаты по множителям** на экране награды;
  - **кэш-паки «N часов твоего дохода»**;
  - **микро-оффер на экране награды** (x2 за R$5);
  - **цены под Roblox Plus** (`GetProductInfoAsync`) и бонус Plus;
  - бусты на весь сервер с подписью «кто купил» (было и у Fish: Server Luck);
  - **Skips** (claim all, get daily now, quest done/new quest, save streak);
  - First Purchase Bonus;
  - ачивки со звёздами → титулы над головой;
  - туториал-квест «Getting Started N/10» с наградами и кнопкой «сделать»;
  - подсказка «YOU CAN AFFORD → сделать».
- **Приёмы под конкретный жанр** (если будет игра-ремесло):
  - кат-камера before/after;
  - «видео» с колесом просмотров;
  - заказ с картинкой цели и оценкой в звёздах;
  - NPC-наставник с облачком.
- **UI:** приём «рамка окна = символ темы» (полоса барбер-шеста). Магазин с ярлыками-ленточками и вертикальными вкладками — референс раскладки для темы Studs ([[Task Router]]).
- **Сравнение с [[Cast For Fish]]:** обе игры вышли в ноябре 2026. Одинаковый набор удержания и монетизации, разный core: у Fish крутка удачи, здесь мини-игра на навык. Общее, что работает у обеих: **оффер следующего апгрейда / «можешь купить»**, **буст на весь сервер**, **цель всегда на HUD**.

## Источники
- Видео владельца 03.12.2026 (`2026-12-03 20-25-24.mp4`, Telegram), 192 с; кадры и ужатая копия в vault.
- Roblox API 05.12.2026 ~15:40 UTC:
  - `games.roblox.com/v1/games?universeIds=10773971368` (онлайн, визиты, фавориты, создана);
  - `games/votes`;
  - `groups.roblox.com/v1/groups/406621119`;
  - `apis.roblox.com/game-passes/v1/universes/10773971368/game-passes` (18 пассов);
  - поиск `apis.roblox.com/search-api/omni-search?searchQuery=barber empire`.
- Название игры сначала подсказал поиск: гайд allthings.how ([1](https://allthings.how/?p=372895), [2](https://allthings.how/?p=372010)) с Rookie Barber и Tip Jar. Подтвердили по создателю «had to get bro right» (тот же, что в попапе группы на 46 с) и по описанию.

Связано: [[Home]], [[Cast For Fish]], [[Monetization Tricks]], [[Starter Kit]], [[Gamedev Priorities]]
