---
type: game
tags: [game, ours]
status: active
updated: 2026-11-22
---
# Catch the Artist

- Владелец: британец, я — разработчик с долей (код и почти всё остальное).
- Задача до ≈26.11: [[Owner Report — AI Games on Roblox]].
- **Аудитория 16+ (вынужденно):** в игре есть free draw (свободное рисование), такие игры нельзя на все возрасты. Значит советы [[Tap]] про 16+ прямо про нас: платёжеспособная аудитория, Kids & Select не наш путь.
- Монетизация: модель A или B — решаем по ситуации ([[Monetization Models]]).
- ❓ Добавить: ссылка на игру, текущие метрики, жанр, что уже сделано.

## Снимок r-projects (20.11)
- [[Catch the Artist — ARCHITECTURE]]
- [[Catch the Artist — P0-FIXES-2026-11-18]]
- [[Catch the Artist — README]]
- [[Catch the Artist — TODO-growth]]

## Открытые задачи
- 🔴 [[Catch the Artist — Feedback & Errors 2026-11]]: фидбек игроков и ошибки 22.11, всё надо решить (пустые рисунки, камера, выход до голосования и др.)

## Окна загрузки рисунка, 9.12 (после отката)
- Sonnet заново собрал загрузку/проверку рисунков, но окна были самодельные. Пересобрал по скиллу `roblox-ui-designer` из своих Bespoke-деталей игры (окно подтверждения CTA). Кнопка SUBMIT, «Finish drawing?», подсказка у окна Roblox и карточка статуса с мини-играми. Цифры проверены на телефоне 844×390 и 667×375, планшете и ПК: ничего не вылезает.
- Сборщик: `ServerStorage.UIBuilders.BuildUploadUI` (плейс матча «Game»). Скрины до/после: `03 References/files/catch-the-artist/upload-ui/`.
- Прошлые окна v3 (по эталону Speed Draw) остались только в лобби-плейсе: `StarterGui.DrawModeration`, спека `CatchTheArtist/etalons/moderation-spec.md`.
- Владелец 9.12: «верни» прошлые окна v3. Вернул в плейс матча: UIKit, `ModerationView`, `StarterGui.DrawModeration` (сборщик `BuildModerationFrames` v4). Без фиолетовой иконки сверху. Flappy Bird убран, Paint Pop: под окном Roblox в загрузке и в карточке по кнопке «Play game». «Try again» под окном Roblox. Кнопка SUBMIT и «Finish drawing?» остались в Bespoke. Скрины `v4-*.png`.
- Плейс не сохранён, ждёт «ок» владельца.

## План (идеи на будущее, владелец 23.11)
- **Серверы по языкам** — игроки жалуются на языковой барьер.
- **Про-комнаты** — для опытных игроков.
- **Серверы только с войс-чатом.**
- Темы и цвета палитры — понемногу с каждым апдейтом.

### Аналитика
- [files/analytics/2026-11-15/opencloud-daily.tsv](<Catch the Artist/files/analytics/2026-11-15/opencloud-daily.tsv>)
- [files/analytics/2026-11-18/opencloud-daily.tsv](<Catch the Artist/files/analytics/2026-11-18/opencloud-daily.tsv>)
