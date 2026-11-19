---
type: workflow
tags: [workflow, starter-kit]
status: in-progress
updated: 2026-11-19
---
# Starter Kit (спека для десктоп-агента)

Цель: новая игра стартует на ~60–70% готовой — меняем только core loop, тему и `Config`. См. [[Quality Strategy]].

## Где живёт
- Код — новый скилл `rstudio-skills/roblox-starter-kit/` (по образцу UIKit: `SKILL.md` + `kit/*.luau` + `README`), чтобы ставить в любую игру одной командой.
- Источник систем: существующие игры пользователя (Catch the Artist, Cheese Horror) — **переносить проверенное, а не писать с нуля**.

## Модули (config-driven, один `Config` на игру)
| Модуль | Требования |
|---|---|
| Data | сохранение с ретраями; **никогда не вайпать профиль при ошибке загрузки**; автосейв + сейв при выходе |
| Economy / Shop | валюта, магазин, **сервер проверяет каждую покупку и выплату** |
| Monetization | game passes, dev products, ProcessReceipt без двойной выдачи; дешёвый первый товар, стартер-пак |
| Rebirth | сброс → постоянный множитель |
| Retention | ежедневная награда, спин (1 ч), 3 из 10 челленджей (24 ч), бонус за друзей + инвайт |
| HUD | UIKit, mobile-first (Scale, ~4 кнопки, главная справа внизу), `ui-resources-tips.md` |
| Feedback | SFX-менеджер (повышение тона на сериях), `+N` числа, лёгкий шейк, саспенс награды ([[Game Feel]]) |
| Onboarding | подсветка «что нажать», без стен текста ([[First Minute Checklist]]) |
| Analytics | funnel events на шаги первой минуты |
| Settings | звук/музыка вкл-выкл |

## Готово, когда
Пустой плейс + кит + свой `Config` → играбельный цикл (действие → награда → апгрейд → магазин → сейв) **меньше чем за 1 час**.

## Стиль кода пользователя
Без комментариев (или 1 строка), `warn()` на ошибки, `print()` только отладка, файл целиком.

## Аудит источников
### Unwrap THE Present! (19.11, Studio MCP + `r-projects/Unwrap-the-Present`)
Факт: игровых систем нет. В Studio только карта лобби и библиотеки, `ServerScriptService.Shared/Lobby` и `StarterGui` пустые. В репо — только доки (`ARCHITECTURE.md` = готовая спека для кита).
- **Берём как есть:** ProfileStore (loleris), RemoteBank + TypedRemote, Signal, FormatNumber, TopbarPlus, QuickZone, VFXKit, Fireworks, ObjectShine.
- **Дописать:** Tutorial (стадии, стрелка/подсветка) — ссылается на несуществующие `Shared.Data`, `Frames`, `Packages.Fireworks`, клиент шлёт `AdvanceStage(By)` без проверки → сервер решает сам; RemoteBank — пока только test1/test2; схема данных и PurchaseService из `ARCHITECTURE.md` §2/§4 → в кит как Data/Monetization.
- **Выкинуть:** дубли Signal (SignalBank/ClientSignals) и Fireworks (в Tutorial), лишние `wally`/`aftman` в ExpressivePrompts, LikeGoalSign через roproxy ❓, WindShake/ShapeKit/ExpressivePrompts (не кит, это фичи игры).
- Сохранение, магазин, монетизацию, ребёрты, HUD, ретеншн отсюда брать нечего → источник: Cheese Horror / Catch the Artist.
