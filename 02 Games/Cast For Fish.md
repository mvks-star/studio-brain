---
type: game
tags: [game, competitor, ai-made, fishing, tycoon, simulator]
status: analysed
updated: 2026-12-03
---
# Cast For Fish! (разбор чужой игры, 100% ИИ по словам владельца)

- Ссылка: https://www.roblox.com/games/131424283721618/Cast-For-Fish (universe 10775759810)
- Разработчик: группа **Cmnbltz Studios** (944491240, verified)
- Жанр: Simulation → Tycoon (рыбалка + пруд-тайкун + инкрементал). Сервер на 5 игроков.
- Цифры (games API + страница, 03.12.2026): **создана 10.11.2026**, 8 200 онлайн, **13.35M визитов за 23 дня**, 659 709 фаворитов, лайки 6 810 / 448 (~94%). Бейдж «Welcome» получили 4.69M раз (≈ уникальные игроки). Обновление 03.12, ивент «NEW UPDATE» 05.12.
- Сделана с ИИ: со слов владельца (2.12) ❓ сами не проверяли.
- Видео (без звука, −91 dB): `03 References/files/cast-for-fish/video/` — `gameplay-1_123s_720p.mp4` (оригинал 123 МБ на D:, ужат), `gameplay-2_27s.mp4`. Кадры по экранам: `03 References/files/cast-for-fish/frames/` (45 шт.). Смотрели: кадр/с (видео 1), 2 кадра/с (видео 2), всё подряд + полноразмерные кадры для текста.

## Core loop
1. **Заброс:** у причала «Fish» → «TAP TO CAST!» — вертикальный метр силы (зелёный→красный), `+19` очков; EXIT справа снизу.
2. **Полёт поплавка:** камера летит над водой по зонам; **множитель удачи растёт с дальностью** (11.09x Shallows → 142x Coral Reef → 572x Kelp Forest), подпись зоны. Чем дальше — тем реже рыба.
3. **Поклёвка «!» → мини-игра:** круг из белых плиток-дуг, поплавок, тень рыбы кружит — тянуть.
4. **Ревил:** «SUPER CHANCE 1 in 73» → «LEGENDARY CHANCE 1 in 2,600», буквы имени открываются по одной (`O S S  R A` → MOSS RAY), конфетти/пузыри, белая вспышка, карточка: редкость (Mythic), имя, **$5B/s**, вес 27.2 kg, 1 in 2,600, +49 XP, «TAP TO CONTINUE». Тост «FISHING XP! +32 Cast Power».
5. **PLACE / SELL $75B:** поставить рыбу в свой пруд (доход в секунду) или продать; хотбар рыб снизу ($5B/s, $112/s).
6. Доход капает (деньги растут каждую секунду), → покупка наживки/удочек/тренировка Cast Power → забрасывать дальше → новые зоны → **ребёрт**.
- Цель на HUD: «GOAL Reach Mangrove Swamp — 2.23K / 3.34K Cast Power» (полоска) — всегда видно, к чему идти.

## Прогрессия и системы
- **Cast Power** (2.2K, шестерёнка) — главный стат; растёт от XP за рыбу и «reps» (тренировка, x2 Training Power).
- **23 зоны**, 230 рыб, 12 размеров (до INFINITE 1 in 125,000), мутации Gold/Diamond/Rainbow/Void (из описания).
- **Редкости:** Common, Uncommon, Rare, Epic, Legendary, Mythic, Secret, Divine, Celestial, Eternal, Cosmic (+ Titanic/Gigantic/Huge/Jumbo/Mammoth — размеры в именах рыб над прудами).
- **Bait Shop** (лоток BAIT): наживки Tier 9…18 (Leaf Wriggler, Kelp Knot, Mud Worm, Lily Bud, Swamp Firefly, Snow Flea, Frost Krill, Ice Shrimp, Clay Bead), у каждой «xN Luck», цены $2.1T → $5Qi; EQUIPPED. Попап «NEW BEST BAIT! Kelp Knot x11 Luck — BUY $7.5T» сам предлагает следующую.
- **Rod Shop** (лоток RODS): Bamboo/Reef/Deep Sea/Kelp Rod — «+2/3/4% Strength», $5B, $5T; EQUIP/EQUIPPED.
- **Sell Fish** (лоток SELL): «Backpack value», SELL ALL.
- **My Fish** (пруд): «On your plot 7/10», строки PICK UP / SELL, рюкзак PLACE / TANK / SELL, **EQUIP BEST**.
- **Fish Index:** «5 / 254 fish, 1% complete, 6 / 1.77K variants», по зонам (Shallows, Coral Reef, Deep Sea, Kelp Forest, Mangrove Swamp…), силуэты «???» с замком, шанс открытых (Mythic 1 in 2,600). **Index Rewards:** за 5/10/20/30/45 видов — Lucky Casts, кэш и **+5…10% luck forever**.
- **Rebirth I…V:** нужна конкретная рыба (The Tidefather, Absolute, «CATCH ONE FIRST»); x1→x2 Cash·Luck·Strength. «You start again» (кэш, Cast Power, гантели, наживки/удочки, размер участка, пойманные рыбы) / «You keep» (Index, crate & lantern fish, Lucky Casts, геймпассы и коды, Index luck, ребёрты). Кнопка «MISSING TIDEFATHER».
- **Серверные события:** «Next rift in 8:14: Zones 13, 15, 20, 21» (полоса сверху), **Aurora 2:28** — «Fish in your pen may turn RADIANT (x10 cash)», тост «Aurora has started!». В описании: Thunderstorms, Blood Moons.
- **Luck Bar** (+0% luck), бусты справа снизу с таймерами (1d 22h, 2:22), «100x LUCK USE», «x2/x5» (стек Lucky Casts).
- **Offline:** «WELCOME BACK! You were away for 25 minutes… +$7.19T. Fish earn 25% of their income while you are away, up to 12 hours» — COLLECT / **x2 за R$32**.
- **Лобби:** лидерборды (Top Donators, Luckiest Catch, Top Money, Most Cast Power), **пьедестал Top 3 Donators**, табличка «USE CODE ABYSS in Settings!», стенд ивента «Abyssal Awakening — ends in 1d 22h».
- **Trade** (список игроков сервера, TRADE), Settings: Music/SFX/Ocean&Weather, Visual Quality, Weather Effects, Hide other players' fish, Hide your fish, Trade requests, Skip cutscenes (пасс), выбор катсцен, коды.

## Удержание (бесплатное)
- **Playtime Gifts** (кнопка CLAIM! с счётчиком 4): 12 подарков за время в игре, таймеры 0:29 … 48:29, «Every one is better than the last, and they come back every day», CLAIM ALL; последний — Spirit Lantern + 5 Lucky Casts. Тосты «Gift #3: $2.2T».
- **Daily Rewards** 7 дней: кэш, Lucky Casts, случайные зелья, **Day 7 Cosmic Egg «BEST!»**, «Miss a day and your streak starts again», таймер следующей.
- **Free item** в магазине: Free Fish (Gold Big Pufferfish) → FREE FISH! ревил на весь экран с лучами.
- Prompt «Favorite» после крупной рыбы (Roblox prompt «add Cast For Fish to favorites?») — **момент выбран на пике эмоции**.

## Монетизация (R$, со скринов)
| Что | Цена |
|---|---|
| Spellbound cauldron (Buy x1/x3/x10): 6 рыб 40…1%, каждая «earns % of YOUR best fish» (125%…1500%) | 52 / 128 / 416 |
| Rainbow Crate (LIMITED, «earns like Zone 4–10 fish», ODDS) | 64 / 160 |
| VIP (permanent): +50% cash, Reef Rod, VIP-тег в чате | 120 |
| Lucky Casts паки | 18 / 45 / 192 / 320 |
| **Starter Pack** (one-time): +500 Power, +$10M, Glow Grub x3.3 | 80 |
| **Pro Pack** (one-time, guaranteed spirit Titanic Nine-Tail Kitsune, 650% of best fish forever) | 1040 |
| Server Luck x2→x4→x8→x16→x32 на 15 мин всему серверу («NEXT STEP») | 40 (x2) |
| Cash packs Good/Better/Great/Most Value (+$17.5T…$422T) | 16 / 39 / 52 / 128 |
| Зелья 15 мин: x2 Luck / Cash / Strength / ALL | 32 / 20 / 20 / 64 |
| Пассы: x2 Cash 64, x2 Training Power 96, Skip Cutscenes 120, x2 Luck 160, Auto Cast 120, Offline Pro (x2 offline, до 24 ч) 80 | — |
| HUD: «AUTO CAST GET», «Random Fish» R$40 справа сверху, «x2 offline R$32», «Starter pack 80» плитка справа «Hides in 9:53» | — |
- Шапка магазина: **SUPPORT** (донат) + **GIFT!** (подарок другому). Лидерборд и пьедестал донатеров — социальная награда за донат.

## UI / стиль
- Окна: цветная шапка-градиент с бликом-«слэшем», тёмно-коричневое тело с пузырьками, красный круглый X; секции «Potions / Gamepasses / Packs» — тёмные пилюли-разделители. Плитки — яркие карточки с лучами за иконкой. Зелёные кнопки цены с иконкой R$.
- HUD: слева сверху «Random Fish» (лучи), слева 3 большие квадратные плитки Index / Shop / Rebirth, ниже Cast Power и деньги крупным; справа большая «Fish», плитка оффера с таймером; снизу-слева пилюли-бусты. Мир — воксель/«LEGO» с шашечками, неон.
- Сок: тосты сверху по центру, белая вспышка на ревил, буквы имени по одной, конфетти, искры по экрану, камера-полёт заброса.

## Почему работает (выводы, ❓ наши)
1. **Один жест = азарт:** заброс-метр + полёт с растущим «572x LUCK» — каждая попытка как крутка гачи, но «скилловая».
2. **Ревил как в RNG-играх** (1 in 2,600, буквы по одной) — механика «Sol's RNG» в рыбалке.
3. **Тайкун-пруд** даёт пассивный доход + offline → вернуться; огромные числа ($T, $Qi) = инкрементал.
4. **Монетизация через «% от лучшей рыбы»** — предметы масштабируются с прогрессом, не устаревают.
5. **Server Luck** — покупка за весь сервер (соц. давление, видно всем).
6. Цель всегда на экране (GOAL), очередь задач: подарки → дейлик → индекс → ребёрт.
7. Скорость: 13M визитов за 3 недели при 5 игроков на сервер.

## Что берём себе (в кит / системы)
- Есть в ките: Daily, Playtime gifts, Codes, Shop, Gamepasses, Leaderboards, Rebirth-заготовка, Social, Admin, Rounds.
- **Нет в ките, стоит сделать (кандидаты в [[Systems Roadmap]])**: Offline earnings + x2 за R$; Index с наградами «+luck forever»; серверные события с таймером (rift/aurora) и серверная удача за R$ со ступенями; «NEW BEST X» авто-оффер следующего апгрейда; донат-лидерборд + пьедестал; Free item → favorite prompt на пике; GOAL-полоска на HUD; ревил редкости (шанс + буквы).
- UI: раскладка магазина (секции-пилюли, one-time паки, ступени server luck) — как референс раскладки для нашей темы Studs ([[Task Router]]).

## Источники
- Видео владельца 03.12.2026 (2 шт., локально `D:\2026-12-03 20-19-39.mp4`, `20-21-45.mp4`), кадры в vault.
- Roblox games API `games.roblox.com/v1/games?universeIds=10775759810` и страница игры, 03.12.2026 ~18:30 UTC.

Связано: [[Home]], [[Systems Roadmap]], [[Game in 3 Days Pipeline]]
