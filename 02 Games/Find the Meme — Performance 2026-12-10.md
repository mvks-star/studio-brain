---
type: game
tags: [game, performance, find-the-meme]
status: active
updated: 2026-12-10
---
# Find the Meme — перфоманс-аудит (2026-12-10)

Связано: [[Find the Meme]]. Делалось по скиллам `rbx-perf-profiling` (LibMP / MicroProfiler) и `rbx-scene-analysis`. Плейтест в Studio, один игрок у спавна.
Creator Hub: средний клиентский FPS **45**, crash 0.17%, память сервера 391 MB.

## Замеры
**Клиент (MicroProfiler, 44 кадра):** 13.4 мс/кадр (p95 15.1). Основное время — `Present`, то есть ожидание GPU/vsync. Работа CPU: рендер-подготовка ~3 мс, из неё UI (`Prepare2dWindow` + `fillGuiVertices`) ~1.2 мс, тени ~0.5 мс, Heartbeat-скрипты ~0.5 мс на воркер. На ПК всё легко; телефоны в 3–5 раз медленнее, отсюда средние 45 FPS.
**Рендер у спавна:** 283k треугольников, **187 draw calls, из них 101 — тени** (54%). Ориентир для 60 FPS: ~800k треугольников и ~600 draw calls.
**Сцена:** 18.7k инстансов у клиента, на сервере 11k деталей (CastShadow 7k, из них 2004 мелких < 4 studs; CanTouch 10.4k).
- Самые тяжёлые группы: Map 3045 деталей (Bases 1585, Decorations 1116), Locations 2695 (Shop 828, Cinema 806), TpParts 2623, Caverna 1506, Obbies 789.
- UI в мире: 139 BillboardGui (у 129 нет MaxDistance; 84 — на мемах в BrainrotsNoTunnel), 133 SurfaceGui (110 — в обби на клавишах). В StarterGui 1008 UIStroke и 436 UIGradient.
**Сервер:** Heartbeat 0.56 мс, физика 0.06 мс — запас большой. **Отдача данных 65 KB/s на одного игрока** — много.
**Причина трафика:** 10 серверных скриптов каждый Heartbeat двигают заякоренные детали (9× `Rotation` на витринах `Workspace.Gamepasses`, `BrainrotsNoTunnel.NyanCat.Script`). Каждый CFrame уходит всем клиентам ~60 раз в секунду.
**Стриминг:** включён, `StreamingTargetRadius 1024` (почти вся карта у клиента).
**Память:** Lua heap в Studio раздут (сервер и клиент в одном процессе) — не показатель. Утечек почти нет (17 объектов, в основном движок).

## План (по эффекту для телефонов)
| # | Что сделать | Ожидаемо | Риск |
|---|---|---|---|
| 1 | **Тени:** `CastShadow = false` у мелочи (< 4 studs, 2004 шт.), у декора внутри зданий, у клавиш обби и травы | shadow draw calls 101 → ~40, GPU −15–25% → **+4–8 FPS** на средних телефонах | почти нулевой, визуально незаметно |
| 2 | **Billboard/SurfaceGui:** `MaxDistance` 60–120 у 129 билбордов (мемы, витрины), SurfaceGui клавиш обби → `MaxDistance` / одна текстура Decal вместо GUI | UI-рендер 1.2 мс → ~0.4 мс на ПК, ×3–4 на телефоне → **+2–5 FPS** | низкий; проверить, что подсказки видны вблизи |
| 3 | **Анимацию витрин и NyanCat — на клиент:** один LocalScript по тегу (`Float`/`Swing`) вместо 10 серверных Heartbeat | трафик 65 → ~25–35 KB/s на игрока, плавнее движение, меньше пинг-фризов; FPS +0–2 | низкий |
| 4 | **Стриминг:** `StreamingTargetRadius` 1024 → 256–384; Locations (Shop, Cinema, Forest, Lake, Maze — это ТП-комнаты) → `ModelStreamingMode = Atomic` + подгрузка при телепорте (`RequestStreamAroundAsync`) | у клиента −3–5k деталей и −20–35% памяти; меньше вылетов на слабых телефонах (crash 0.17%), **+2–4 FPS** | средний: проверить телепорты и поиск мемов в дальних зонах |
| 5 | **Коллизии/касания:** `CanTouch = false` у всего декора без `Touched`, `CanCollide = false` у недостижимого декора, `CanQuery = false` у мелочи | физическая память −20–30%, CPU физики чуть меньше; FPS ~+0–1 | низкий; не трогать детали с TouchTransmitter |
| 6 | **Дубли деталей:** Bases (1585) и Decorations (1116) — склеить повторяющиеся куски в MeshPart/Union, где их много одинаковых | меньше draw calls и инстансов, **+1–3 FPS**, быстрее загрузка | средний, ручная работа |
| 7 | UI: 1008 UIStroke в StarterGui — оставить; уже сделано: 19 одинаковых скриптов градиента и блика → один `UIAnimations` | +1–3 FPS при открытом магазине | сделано |

**Итого (оценка ❓, проверить на телефоне через Creator Hub → Performance):**
- Пункты 1–4 вместе на средних и слабых телефонах: с ~45 до **~55–60 FPS**, то есть примерно **+20–30%**.
- Память клиента: **−20–35%**.
- Трафик: **≈ вдвое меньше**.
- На ПК почти ничего не изменится: там уже упор в vsync.
- Самое выгодное по соотношению «эффект/усилия»: пункты 1, 2 и 3, это 1–2 часа работы.

## Как проверить после правок
Creator Hub → Performance: Client frame rate (сейчас 45), Client memory, Crash rate (0.17%). В Studio: тот же замер `GetTriangleCompositionAsync` у спавна (draw calls 187 → цель < 120) и `Stats.DataSendKbps` на сервере (65 → цель < 35).

## Сделано 2026-12-10 (не протестировано, плейс не сохранён)
- Тени выключены у 1985 мелких деталей (атрибут `PerfShadowOff`).
- `MaxDistance = 120`: 109 BillboardGui в мире, 9 в шаблонах спавна (`BossGui` у боссов не трогали), 110 SurfaceGui на клавишах обби. Старое значение в атрибуте `PerfOrigMaxDistance`.
- Покачивание витрин пассов (9× `Rotation`) и NyanCat перенесено на клиент: `StarterPlayerScripts.WorldMotion`, теги `FloatBob` / `SwingX`; оригиналы лежат в `ServerStorage.UIBackups.ServerMotionScripts_20261210`.
- `StreamingTargetRadius` 1024 → 400; в `LocationTeleports`, `ShailushaiTeleport` и `SpawnTeleportClient` добавлен `RequestStreamAroundAsync` перед телепортом.
- Раньше: 19 одинаковых UI-скриптов (радужный градиент и блик) заменены на `StarterPlayerScripts.UIAnimations`.
- Пункт 5 (CanTouch / CanCollide) — **владелец решил не делать**. Пункт 6 (склейка деталей) — нет.

## TODO (решения владельца 2026-12-10)
- [ ] **Убивалки → телепорт на спавн.** Детали, которые убивают (лава, кислота, обби и т.п.), не убивают, а переносят игрока на спавн; скрипты убивалок свести в один (тег + один серверный обработчик), без смерти и респавна. Не будет лишней пересборки персонажа, лагов респавна и потери прогресса.
- [ ] **Переделать некоторые локации** (какие — уточнить у владельца; кандидаты по весу: Shop 828 деталей, Cinema 806, Caverna 1506, TpParts 2623).
- [ ] **Почистить пустые инстансы:** пустые Folder и Model и прочий мусор. Перед удалением убедиться, что их никто не использует: поиск имени по всем скриптам (`WaitForChild`/`FindFirstChild`/путь), теги, ObjectValue, и только потом удалять. Бэкап удалённого — в `ServerStorage.UIBackups`.
- [ ] **Следующая неделя: полностью переработать систему лаки-блоков** (`LuckyBlockConfig`, `LuckyBlocksModule`, `LuckyBlockRemotes`, `LuckyBlockAnimation`, `TimerClientScript` ×2; продукты LuckyBlockLuck4x/10x/Skip ещё не созданы, id = 0).
