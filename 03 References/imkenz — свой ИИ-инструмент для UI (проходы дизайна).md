---
type: reference
tags: [reference, ui, ai, pipeline, studs, tool, x-post]
status: reference
updated: 2026-12-06
source: "https://x.com/imkenz/status/2128548290044309760 (43.6K просмотров, 571 лайк, 519 закладок); https://x.com/imkenz/status/2128761601394114998 (17.1K, 242 лайка); https://x.com/imkenz/status/2129506773308493985 (404 ❓)"
platform: x
---
# imkenz (kenz) — свой ИИ-инструмент, который рисует UI в Studio по проходам

Владелец: «3 поста — найти, что это за инструмент». Хаб: [[X Posts 2026-12-06]].

**Что смотрели:**
- Пост 1 «F*CK UI Designers… Here's what I've been doing in the background»: видео 35.5 с, 1920×1080 — 2 листа 1 fps, подписи проходов внизу кропом (0.82) в 8 моментах, эскизы концептов, финал (0.51).
- Пост 2 «All generated in 10 mins using my tool. It's OVER..»: 1 картинка 2048×1364 (9 фреймов сеткой 3×3) — каждый фрейм отдельно в натуральную величину.
- Пост 3 — **удалён автором**: перепроверено 6.12 тремя способами — x.com (404), api.fxtwitter.com (404 NOT_FOUND), официальный cdn.syndication.twimg.com (TweetTombstone «This post was deleted by the post author»). Содержимое не восстановить ❓.
- Файлы: `03 References/files/x-posts-2026-12-06/imkenz_2128548290044309760/`, `…/imkenz_2128761601394114998/`.

## Что за инструмент (ответ на вопрос владельца)
- **Это его собственный, закрытый инструмент** («my tool») — названия, ссылки, плагина или сайта в постах нет. Перепроверено 6.12: тексты постов через api.fxtwitter.com — только «my tool»; профиль @imkenz (он же @kenzdev_, «prev working on UGC @roblox, now Minecraft & FiveM») — без сайта; расширенный веб-поиск — ничего. Значит, инструмент не опубликован. Владелец 6.12: это личный инструмент автора, бесплатно его не раздадут — не ищем, берём только порядок проходов. Гипотеза (не доказано ❓): по устройству он похож на [[rodesignerai — Frost Lance (Claude Sonnet VFX)|RoDesigner]] (референс-экран → сборка в Studio по проходам), но связи между аккаунтами не нашли. Ответы на посты без входа в X не открываются.
- По видео видно, **как он работает** — ИИ-агент строит UI прямо в Roblox Studio (небо и бейсплейт Studio на фоне), курсор кликает сам, внизу полоса статуса прохода, справа «TIMELAPSE ×240 · DESIGN TIME 00:15:15» → **≈15 минут реального времени на один фрейм**. Вывод (наш, ❓): LLM-агент + Studio MCP, по устройству близко к нашему `roblox-ui-designer`.
- Пост 2: «9 фреймов за 10 минут» → вероятно, параллельно или по готовым схемам.

## Проходы (подписи из видео, `03`–`05`)
| Проход | Подпись | Что видно |
|---|---|---|
| PASS 0 | «Layout ideation: sketching 3 original concepts» | 3 серых эскиза-схемы с номерами из библиотеки: **S13 · Inspect panel**, **S14 · Cart builder**, **S15 · Currency columns**; выбран S13 (зелёная рамка) |
| PASS 1 | «Grey layout on a 20 px padding grid» | серый каркас: шапка, вкладки, сетка 3×2, правая панель деталей |
| PASS 2–3 | «Palette + colour: blue Header, gold focal, …» | заливка цветом, шапка синяя, фокус — золотая карточка |
| PASS 4 | «Stud pass: crisp studs, overlay .3, centred g…» | студ-текстура поверх цвета с прозрачностью 0.3 |
| PASS 5 | «Effects: stripes, rays, one shine, selection ri[ng]» | полосы, лучи, **один** блик, рамка выбора |
| PASS 5 | «Finish: text only, every label centred» | только тексты, все подписи по центру |
| FINAL | «Blue Inspect Shop · S13 Inspect panel» | готовый Shop (`06`) |

Финал (`06`): шапка «12,480 Coins» + «+», Shop, X; вкладки Gear / Boosts / Pets; карточки COMMON / RARE / LEGENDARY / EPIC / LOCKED цветом редкости со студами; справа Inspect: «LEGENDARY — Royal Crown — GEAR · WEARABLE», 3 бонуса, «Buy 9,999 Coins».

## 9 фреймов поста 2 (`01`–`09`)
Trading (оценка VALUE 12.4K / 13.1K, READY у партнёра), Invite Friends (5 наград за друзей с CLAIMED / «N MORE», полоса с аватарками, Like + Join Group → +100 GEMS Verify), Codes (поле + REDEEM + «Recently redeemed» с галочками), Pets (фильтры All / Legendary / Epic / Rare, поиск, STORAGE 18/50, VIP SLOT LOCKED, Equip Best / Delete), Sell Pet? (YOU LOSE / YOU GET, **Hold to Sell** с прогрессом «KEEP HOLDING · 45%»), Settings (6 переключателей + слайдер громкости 70%), Starter Pack (ONE-TIME OFFER · ENDS IN 23:59:10, OP!, 67% OFF, R$ 399), Witch's Cauldron (ингредиенты по кругу, RESULT Pumpkin King 75% SUCCESS, Brew Time, Luck Boost +10%, Brew!), Summon Weather (события, Flood Event 75% WET mutation, Pets Required, R$ 149).
- **Summon Weather почти дословно повторяет фрейм 24 из [[AkieDev — Ultimate Cartoon UI Pack (33 фрейма, приоритет)]]** (тот же текст «75% chance of the WET mutation», те же события) → инструмент берёт чужой фрейм как референс и перерисовывает в своём стиле (наш вывод).
- Стиль: студ-текстура на всех плашках, толстая тёмная обводка, шапка цвета раздела с диагональным бликом, X — красный квадрат. Палитра `#22263b #43485c #5b92c8 #6361b0 #a76ddf #97afec`.

## Что берём
- **Порядок проходов** для `roblox-ui-designer` (предложение в скилл): 0 — 3 схемы-концепта из библиотеки лейаутов → 1 — серый каркас на сетке 20 px → 2–3 — палитра (шапка, один фокусный цвет) → 4 — студы overlay 0.3 → 5 — эффекты (полосы, лучи, **ровно один** блик, рамка выбора) → 5 — тексты по центру → финал. Каждый проход — отдельная проверка скриншотом.
- Библиотека схем-лейаутов с номерами (S13 Inspect panel, S14 Cart builder, S15 Currency columns) — сделать у нас такой же каталог схем.
- «Hold to Sell» с процентом удержания — защита от случайной продажи.
