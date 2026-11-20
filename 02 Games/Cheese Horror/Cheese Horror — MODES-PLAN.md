---
type: source
tags: [snapshot, cheese-horror]
status: snapshot
updated: 2026-11-20
source: "r-projects/Cheese-Horror/MODES-PLAN.md"
---
> Снимок `r-projects/Cheese-Horror/MODES-PLAN.md` (2026-11-20). Правки — в репозитории, сюда только переснимать. Карточка: [[Cheese Horror]] · Репозиторий: [[r-projects]]

# Cheese [Horror]: game modes, chapters and the Nov 10 event

Written 2026-11-06. Goal: players shouldn't get bored after one escape. Each visit can be a different game, which gives a reason to come back (D1) and to play longer (minutes per DAU).

## 1. Mode rotation, every 12 hours (ship Nov 10)

- One mode for **all servers at once**, calculated from server time: `index = (os.time() // 43200) % #modes`. No DataStore and no MessagingService needed, and every server agrees.
- The lobby shows the mode's name, a short line and "NEXT MODE IN 00:00:00:00".
- Notification at the switch: "New mode: Rat Rush!"
- Each mode is only a config entry over the existing systems (`RatConfig`, `CollectablesService`, `Lighting`, coin multiplier). There are no new maps.

| Mode | What changes | Reward | Why it's fun |
|---|---|---|---|
| **Classic** | Normal game | ×1 | The base |
| **Rat Rush** | **2 AI rats** (on full servers), rat a little faster | ×2 coins | More tension; players asked for scarier |
| **Lights Out** | Almost no light, cheese glows, flashlight battery drains slower | ×1.5 coins | Horror, and the flashlight finally matters |
| **Speedrun** | 8-minute run timer on screen, best times on a board | +150 coins for an escape under the timer | Replay value, flexing on the board |
| **Coin Frenzy** | ×3 coin pickups on the map | — | Feeds the new Item Shop and Limited items before Nov 25 |

Order on Nov 10: Rat Rush → Lights Out → Coin Frenzy → Speedrun → Classic, repeating.
Measure: minutes/DAU and escape rate per mode (`LogCustomEvent("Mode_<name>")` on run start and escape).

## 2. After that (choose by Nov 12–13 numbers)

- **Chapter 2** (~Nov 20): a new map unlocked after the first escape. The owner builds the map; I write the keys/doors/puzzles chain, as in MAP-LOGIC.md. Best for D7 (a long-term goal).
- **Endless** (later): after the vault, the maze reshuffles (keys and cheese in new places), +1 floor each time, and coins grow per floor. It needs randomized giver/cheese positions, so it costs more to build than modes.
- Modes can rotate inside Chapter 2 later at no extra cost.

## 3. The Nov 10 event (Creator Hub event id 2678164256515555941, "New Update")

**Title:** 🌀 NEW MODES UPDATE
**Subtitle:** NEW MODE EVERY 12H
**Description (English, as players see it):**

> A new game mode every 12 hours!
> 🐀🐀 RAT RUSH — two rats hunt you. Double coins!
> 🔦 LIGHTS OUT — total darkness. Only your flashlight can save you.
> ⏱️ SPEEDRUN — beat the clock for bonus coins.
> 💰 COIN FRENZY — triple coins in the maze.
> Also: new Item Shop with LIMITED items (gone Nov 25!), free revives and hints for watching an ad, easier wire puzzle on phones.

**Picture theme:** the same style as the Halloween Pt.2 thumbnail (big 3D title in the middle, grey rat on the left, scared Roblox noob on the right). Not Halloween: a dark cheese maze with yellow cheese walls, and two rats with glowing eyes to show "more rats". Add a flashlight beam, a stopwatch and flying coins as the mode icons. Bright colors that read on a small icon.

**Prompt for Gemini (in Russian, attach the Halloween Pt.2 thumbnail as the style reference):**

> Сделай яркую обложку для Roblox-игры в точно таком же стиле, как на приложенной картинке «HALLOWEEN UPDATE PART 2»: мультяшный 3D-рендер, насыщенные цвета, мягкий объёмный свет, сильный контраст, всё читается даже в маленьком размере. Формат 16:9.
>
> Сцена: тёмный лабиринт из огромных стен жёлтого дырявого сыра, лёгкий туман, тёплые оранжево-жёлтые блики, кое-где лежат золотые монеты. Без тыкв, паутины и луны — это уже не Хэллоуин.
>
> Слева — большая серая крыса с розовыми ушами и красным носом (как на референсе), глаза светятся зелёным, за ней из темноты выглядывает вторая такая же крыса — их теперь две. Справа — испуганный Roblox-персонаж (рыжие волосы, чёрная куртка, синяя футболка, зелёные штаны) бежит и светит фонариком: от фонарика идёт яркий луч света через сцену.
>
> По центру крупный объёмный заголовок в 3 строки, как на референсе: верхняя строка «NEW MODES» — белые толстые буквы с тёмной обводкой; средняя строка «UPDATE» — самая крупная, белая с тенью; нижняя строка «EVERY 12H» — ярко-зелёные буквы с тёмно-зелёной обводкой. Вокруг заголовка маленькие светящиеся иконки режимов: две крысы, фонарик, секундомер, стопка золотых монет.
>
> Стиль Roblox-миниатюры, без лишнего текста, без логотипов, без водяных знаков.

To put this text on the event in Creator Hub, either paste it yourself or tell me and I'll update it through Open Cloud (`PATCH /virtual-events/v3/game-events/2678164256515555941`).

## 4. Event board automation

- **Now:** the board reads `ReplicatedStorage.Configs.EventsConfig`. To add the next event: create it in Creator Hub, then add a line with the id, title and start/end in UTC. The board switches by itself when an event ends.
- **Fully automatic (optional):** create an API key with `universe.event:read` for this game, then add it in Creator Hub → Secrets as `OpenCloudSecret` (domain `apis.roblox.com`). After that, the server reads public events from Open Cloud every 15 minutes, and the config is only needed to rename titles.
