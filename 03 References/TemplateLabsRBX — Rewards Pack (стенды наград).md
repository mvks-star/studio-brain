---
type: reference
tags: [reference, models, podiums, lobby, rewards, studs, x-post]
status: reference
updated: 2026-12-06
source: "https://x.com/TemplateLabsRBX/status/2127790002029703369 (2K просмотров, 43 лайка)"
platform: x
---
# Template Labs — Rewards Pack (стенды наград для лобби)

«Our Rewards Pack… Give daily rewards, playtime rewards and prize wheels their own spot in your lobby. 6 podium designs in Smooth and Stud, 38 props, 6 beam effects. $8.99 / 3 379 R$». Только референс. Хаб: [[X Posts 2026-12-06]].

**Что смотрели:** видео 33 с, 1920×1080 — 2 листа 1 fps, 6 кадров целиком, 2 кропа в натуральную величину (≈1.0), фазы колец-бимов шагом 100 мс (анимации у колец нет — просто светятся, в заметку не брали). Файлы: `03 References/files/x-posts-2026-12-06/TemplateLabsRBX_2127790002029703369/`.

| Файл | Что |
|---|---|
| `01-overview-smooth-vs-studded` | весь пак сверху: Smooth Podiums / Studded Podiums / Beam Effects / Smooth и Studded Reward Props |
| `02-studded-podiums-6` | 6 стендов: Group Rewards, Chest Rewards, Spin the Wheel, Leaderboards, Playtime Rewards, Daily Rewards |
| `04-native-…`, `05-native-…` | крупно: мешки с самоцветами, пьедестал 1-2-3, сундуки, колесо, подарки |
| `06-spin-wheel-studded-closeup` | колесо фортуны на постаменте, студ-текстура |
| `07-smooth-reward-props` | 38 пропов: сундуки 3 размеров, мешки, подарки, монеты, кристаллы |
| `08-beam-effects-rings` | 6 колец-бимов (розовое, сиреневое, белое, зелёное, жёлтое, голубое) |

## Аспекты
- **Стенд = круг-бим на полу + пропы + BillboardGui-подпись** (название цветом + строка-подсказка: «Join the Group to claim», «Step in the circle to SPIN», «00:00:00 Remaining», «Ready to claim!!!»). Игрок встаёт в круг — срабатывает награда.
- Цвет круга = тип награды (зелёный — группа, жёлтый — сундук, розовый — плейтайм…).
- **Две версии одного ассета: Smooth и Studded** (та же форма, студы — текстурой по граням). Палитра: тёмно-сиреневый постамент `#2a304b`, фиолетовый `#635ba6`, красный `#ac2326`, золото `#d1bc32`, голубой кристалл `#9dbec4`.
- Пропы толстые, «игрушечные»: золотая окантовка на всех углах сундуков и подарков, мягкие скругления.
- Подача: модели на синей «чертёжной» сетке с подписями секций — так удобно показывать пак.

## Что берём
- Лобби-хаб наград: Daily / Playtime / Group / Chest / Wheel / Leaderboard — каждый как физический стенд с кругом и билбордом, а не только кнопка в HUD. Связь со [[Starter Kit]] (daily, playtime, codes уже есть) — стенды как 3D-вход в те же системы.
- Правило ассета «Smooth + Studded версия» → для [[Low-poly Model Pipeline]] (одна форма, студы отдельной текстурой/материалом).
- Подпись-билборд: заголовок цветом типа + серая строка состояния с таймером.
