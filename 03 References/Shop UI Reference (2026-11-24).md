---
type: reference
tags: [reference, ui, shop, hud, monetization]
status: reference
updated: 2026-11-24
source: "Скриншоты от владельца 24.11, игра **Bizarre Run** (JoJo-стиль: игра и GUI)"
platform: other
---
# Shop UI Reference (2026-11-24) — Bizarre Run

Прислано владельцем 24.11, разбор с его пояснениями. Правила перенесены в `rstudio-skills/roblox-ui-designer/reference/ux-patterns.md` (Shop / HUD). Связано: [[Monetization Tricks]], [[Starter Kit]], [[roblox-ui-designer]].
Файлы: `03 References/files/ui/shop-ref-2026-11-24/`. Плюс GUI Catch the Artist целиком: `rstudio-skills/roblox-starter-kit/assets/CatchTheArtistFrames.rbxm` (там и спец-оффер `LimitedOfferFrame`).

## 1. Топбар (`01-topbar-info-buttons.png`)
![[01-topbar-info-buttons.png]]
- Рядом с кнопками Roblox (меню, чат, микрофон) — тёмные «таблетки» TopbarPlus: ♡ Emotes, Settings, Daily Rewards.
- Зачем (владелец): второстепенные, но нужные окна уходят наверх, левый/правый HUD не засоряется.

## 2. Friend Boost (`02-friend-boost-invite.png`)
![[02-friend-boost-invite.png]]
- Над зелёной кнопкой «Invite Friends» (ромбы, наклон) — заголовок «FRIEND BOOST» и золотом «+5% CASH PER FRIEND».
- Сразу видно, что и сколько даёт приглашение.

## 3. Магазин — Featured / Items (`03-shop-featured-items.webp`)
![[03-shop-featured-items.webp]]
- Фиолетовая рамка с декором, заголовок «SHOP», крестик. **Сверху навигация-вкладки:** Featured (жёлтая, активная) · Items · Passes · Cash · Limiteds — прыгают к разделу, не надо листать. Вариант: вкладки столбиком слева.
- **Всё — один ScrollingFrame**, разделы со звёздочкой и заголовком, паддинги между карточками.
- Featured: 2 бандла — «VIP» (предметы через «+», «+ MORE», «2X MONEY, VIP CHAT TAG & MORE», «1,300+ OF LOOT», цена **~~999~~ 640**) и «Week 2 Bundle» (радужный заголовок, «$10,000 Cash + … », «READY TO HAVE YOUR FIRST BITE? RAWR!», **~~599~~ 400**).
- Зачёркнутая цена: искусственная или (идея) реальная базовая для подписчиков Roblox Plus.
- **Кнопка подарка** (золотой квадрат с подарком) рядом с ценой у каждого товара.
- Items: карточки Arrows / Shiny Arrows / Rokakaka Fruit с подписью что даёт («Roll a random stand») и выбором 1x–10x.

## 4. Магазин — More Cash (`04-shop-more-cash.webp`)
![[04-shop-more-cash.webp]]
- 3 маленьких пака в ряд ($3,000 / 80, $10,000 / 200, $20,000 / 360), ниже 2 широких с сундуками ($40,000 / 640, $65,000 / 1120).
- Смысл: большие паки выгоднее за Robux — подталкивает брать больше. У каждого — подарок.

## 5. Магазин — Limiteds (`05-shop-limiteds.webp`)
![[05-shop-limiteds.webp]]
- Косметика (Necromancer — лошадь, Skull Saddle), цена в Robux, подарок, **таймер под каждым** (3d 0h 38m, 5d 19h 38m).
- Владелец: стоит ниже, потому что это просто косметика, покупается реже.

## 6. Магазин — Codes (`06-shop-codes.png`)
![[06-shop-codes.png]]
- Последний раздел. По центру кратко: «JOIN GROUP + LIKE THE GAME TO USE CODES», «USE CODE 350KLIKES»; поле «Enter Code Here…» и зелёная кнопка Redeem справа.
- **Правило владельца:** коды — внизу магазина, а не в настройках (в Cheese были в настройках — туда почти не заходят). Игрок пролистывает все офферы, пока дойдёт до кодов → бесплатная реклама, вдруг что-то зацепит.

## Выводы
- Для кита: магазин = один скролл с навигацией + разделы в этом порядке + подарок у каждого товара + коды в конце.
- Второстепенные окна — в топбар (TopbarPlus).
- Бонус за друзей писать прямо у кнопки приглашения.
