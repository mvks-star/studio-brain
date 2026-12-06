---
type: reference
tags: [reference, ui, hud, seasonal, christmas, upgrade-tree, ui-animation, x-post]
status: reference
updated: 2026-12-06
source: "https://x.com/KarmaIsABad/status/2128478560209772553 (792 просмотра, 19 лайков)"
platform: x
---
# KarmaIsABad — Christmas UI Pack (зимняя версия пака)

Текст поста: «50% OFF – LIMITED TIME. CHRISTMAS UI PACK: 10+ Fully Editable Frames, 10+ HUD with Custom-Made Icons, BONUS: Upgrade Tree Included! $19.99 or 4,999R$». Тот же автор и тот же набор окон, что в [[KarmaIsABad — «Clean The» Style UI Pack]], но в новогодней обёртке. Хаб: [[X Posts 2026-12-06]].

**Что смотрели:** видео 50.3 с, 1280×720. Скан разницы кадров → 36 сцен; 2 листа (по кадру на сцену), 17 окон кропом (≈0.81 от оригинала, момент удержания), HUD двумя кусками, 2 листа фаз (ребёрт 100 мс, закрытие-открытие окна 67 мс). Файлы: `03 References/files/x-posts-2026-12-06/KarmaIsABad_2128478560209772553/`.

## Окна (`02`–`19`)
| Файл | Окно | Что внутри |
|---|---|---|
| `02` | Welcome Back | Offline Earning 614.4M$, кнопки «Claim x10 R$39» / «Claim» |
| `03` | Exclusive Shop | вкладки Featured / Passes / Items / Codes; Server Luck 1x → 2x «Active 0:14:58» R$25; Exclusive Egg «Limited Time» Buy 1 / Buy 3; кнопка **GIFT!** снаружи окна; стек тостов «Server Luck! unlocked!», «+5k Cash!» |
| `04` | Ultra Pack + Gamepasses | «$100K + 2 OP mystery» R$799; пассы x2 Snow, x2 Speed |
| `05` | Limited Time Items | 4 карточки CHEAP! / BEST DEAL! / SUPER DEAL! / BEST ONE! со снежными «?» |
| `06` | Codes | поле, Release, Verify, «Join our community for exclusive codes!» |
| `07` | Index (0/60) | слева вкладки мутаций NORMAL / GOLD / DIAMOND / RADIOACTIVE / RAINBOW; ряды яиц → 3 «???» на радужных карточках; полоса «Gain +10% Cash Multi for each Egg you've completed» |
| `08` | HUD слева | 2×3 + 1 иконки в рамках цвета раздела: Shop, Index, Playtime, Rebirth «!», Daily, Event Pass «!», Upgrades «!»; деньги «❄ $112k» снизу |
| `09` | HUD центр | список заданий-подсказок (1 Sell equipped! 2 Sell your inventory! 3 How much does this weigh?…) нумерованными синими плашками; «Random Gift» с таймером справа |
| `10` | Rebirth | «x1 Cash → x1.5 Cash» в двух плашках со снежинкой, «Rebirth only consumes Cash», полоса «Cash: 113k$/25k$», Rebirth / Skip Rebirth за R$ |
| `11` | Playtime Rewards | сетка 4×3: Cash / Spin / Gift / Chest / Legendary Egg; состояния Claimed! (тёмная) и Claim! (голубая); «Leaving Resets Progress!» красным |
| `12` | Daily Reward | Day 1–6 мелкие + большой Day 7 «Legendary Egg» на радуге; состояния Claimed (зелёная), таймер «23:58:59», LOCKED! |
| `13` | Event Pass | слева билеты FREE (Owned!) / Premium R$399, «Level 2 Exp 550/2K»; дорожка тиров 1–5 с замками, Skip; Not Ready / Premium |
| `14` | Event Pass — Quests | вкладки Pass / Quests иконками в шапке; задания фиолетовые (+50 Exp) и Daily Quests зелёные (+500 Exp), «Refresh In: 11:12:37» |
| `15` | Upgrade Tree | шестиугольники со связями (Golden Ticket, Frost Medal, Lucky Egg, Winter Champion, Treasure Chest…), OWNED / цена / «!»; тултип «TREASURE CHEST +30% Cash»; стек тостов «X unlocked!»; Exit снизу |
| `16` | Settings | Music / Sound Effects / Receive Gifts — ON, FOV − 70 + |
| `17` | Upgrades | Speed 17 → 18, Carry 1 → 2; кнопки Buy 1 / Buy 8 / Buy 15 за $ и Buy 10 за R$ (фиолетовая) |
| `18` | Gears Shop | Starter / Silver / Royal Gear (Common / Rare / Epic), «Open Time 7s / 5s / 3s», «Luck x1.0 / x1.5 / x2.5»; тост «Not enough cash!» в шапке |
| `19` | Free Reward | «OP! Reward FREE» + задания LIKE THE GAME 0/1, JOIN THE GROUP 0/1, «wait 2 mins to claim», Claim For Free! |

## Стиль (паспорт «новогодней обёртки»)
- **Окно = обычное окно + рамка-гирлянда**: еловые ветки со снегом, ягоды остролиста, шишки, шапка Санты на углу, пряничный человечек, снежинки по краям. Сама панель — голубая `#7d9fca`/`#b3d2fb` с ромбиком-узором, шапка — красная полоса `#cc5f6b`, X — красный квадрат с обводкой.
- **Снег на всём:** верхние вкладки Buy / Base / Sell с шапкой снега и сосульками, снежные шапки на иконках и «?»-плейсхолдерах.
- Кнопки: зелёная (действие / $), фиолетовая (R$), серая (Locked / Claimed), красная (Rebirth).
- Тосты пишутся **прямо в шапке окна** зелёным/красным текстом («Claimed Cash! (x2)», «Not enough cash!») и складываются в стек.
- Палитра (Settings): `#3a6bc7 #6985cd #7d9fca #b3d2fb #cc5f6b #9c5d56 #383239`.

## Анимация
- **Смена окна (`31`, 67 мс):** старое окно исчезает за 1 кадр (≈67 мс, без анимации); новое появляется полупрозрачным ≈0.9 размера и через ≈67 мс уже в полный размер — открытие ≈70–130 мс.
- **Ребёрт (`30`, 100 мс; `31` конец):** клик → экран темнеет, в центре **подарок-иконка** (держится ≈400 мс) → белый круг-вспышка + иконка ребёрта + «REBIRTH 1!» (≈+500 мс) → лучи-санберст и подпись «x1.5 Cash» (+600…800) → затемнение уходит, окно уже «Rebirth: 1» и «x1.5 → x2» (+900) → окно сжимается и закрывается (+1100). Всего ≈1.1 с.

## Что берём
- **Сезонная обёртка поверх готового UI** = рамка-декор + снег на кнопках + сезонные иконки, лейаут не трогаем. Это дешёвый способ сделать «ивент» → в `roblox-ui-designer` (правило «сезонная тема = слой декора»), в [[Monetization Tricks]] (сезонные ивенты).
- Event Pass с вкладками Pass / Quests в шапке и Exp за задания — шаблон сезонного пасса.
- Gears Shop: «быстрее открытие + больше удача = дороже» — понятная лестница цен.
- Тосты в шапке окна вместо отдельного попапа — экономит место.
- Ребёрт-ревил «затемнение → иконка → вспышка → лучи → новое значение» ≈1.1 с → `roblox-ui-motion` (reveal choreography).
