---
type: reference
tags: [reference, ui, studs, akiedev, snapshot-build]
status: approved
updated: 2026-12-06
---
# AkieDev — шесть окон в теме Studs (раскладка AkieDev, вид наш)

Владелец 6.12: «акие дев сделать тематикой беспоук — взять не дизайн, а лейаут». Источник раскладок: [[AkieDev — Ultimate Cartoon UI Pack (33 фрейма, приоритет)]] (фреймы 15, 16, 23, 24, 12, 13). Вид — тема Studs из UIKit (Bespoke), см. [[Bespoke Default Theme Sheets]]. Хаб: [[X Posts 2026-12-06]].

Где: Ragdoll Sledding → `StarterGui.AkieDevSix` (выключен, все окна `Visible = false`). Скрипт сборки: `rstudio-skills/roblox-ui-designer/kit/examples/build_akiedev_six.luau` (копия в `files/ui/akiedev-six-studs/`). Плейс сохранён (версии 63–64).

![[overview-1-gift-welcome-weather.jpg]]
![[overview-2-fuse-friends-community.jpg]]

| Окно | Раскладка AkieDev | Наше |
|---|---|---|
| DontLeaveGift | маленькое окно: заголовок, награда на лучах, Claim | Amber-шапка, «MYSTERY BOX!», кубик на лучах, Claim |
| WelcomeBack | «Offline Earnings», награда, сумма, Claim x10 за R$ + Claim | то же; Claim x10 = Premium с зачёркнутой ценой |
| SummonWeather | слева 5 событий с таймерами, справа описание, 4 нужных предмета, длительность, Purchase | то же; Violet-шапка |
| FuseMachine | 5 предметов → стрелка → 5 результатов, время крафта, Craft | то же |
| FriendRewards | баннер награды, текст, 3 полосы «8/10 Minutes» с аватаркой, Invite | то же |
| CommunityRewards | текст про сервер, поле ника + Verify, плитка награды «OP» / «FREE» | то же + лучи за плиткой |

Контент — заглушки (Item, Mystery Box, коины), иконки без пары — плейсхолдер `121789793513013` (правило скилла).

## Проверки
- Числами: ни один элемент не вылезает из окна (кроме иконки шапки — так задумано в ките), весь текст влезает (`TextFits`).
- Замеров по шлюзу эталонов (spec-карточки, наложение 50 %) ещё нет ❓ — только на глаз по скринам.

## Владелец
- 6.12: «вот так и хотел, сделаны неплохо» — **одобрено** (партия 1).
- Файлы прошлой (остановленной) сессии с нарезкой картинок: `03 References/files/ui/akiedev-six/` — не в git, неверный подход.
## Партия 2 (6.12) — остальные окна AkieDev
`StarterGui.AkieDevBatch2`, скрипт `kit/examples/build_akiedev_batch2.luau` (копия в `files/ui/akiedev-six-studs/`). Ждёт владельца.
![[batch2-1-codes-settings-admin-v1.jpg]]
![[batch2-3-admin-v2.jpg]]
![[batch2-2-message-stats-raritybar.jpg]]

| Окно | AkieDev | Наше |
|---|---|---|
| Codes (17) | строка, поле кода, Redeem | то же |
| Settings (29) | 5 строк: название + On/Off | то же, On = зелёная, Off = красная |
| AdminPanel (33) | игроки / команды / выбранный игрок + Execute / объявления Global, Server, поле | то же; имена — `OnlyTwentyCharacters` (влезают) |
| ServerMessage (30) | заголовок, текст в колодце, Ok | то же, розовая шапка |
| Stats (28) | иконка, название, значение справа | то же |
| RarityBar (31) | полоса редкостей сверху, текущая с иконкой | то же, 10 редкостей |

Из AkieDev теперь не собраны только окна, которые в ките уже есть рецептом (HUD, инвентарь, магазин, батлпасс, дейли, квесты, трейд, ребитх, апгрейды) — их отдельно не перестраивали.