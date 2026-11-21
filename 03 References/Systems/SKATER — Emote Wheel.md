---
type: reference
tags: [reference, systems, skater-studios, ui, emotes]
status: active
updated: 2026-11-21
source: "SKATER STUDIOS «Emote Wheel System», плейс 03 References/files/skater/Emote Wheel System.rbxl; разбор 21.11 через Studio MCP"
---
# SKATER — Emote Wheel

Колесо эмоций: **B** открывает колесо с 4 слотами, в каждом танец + песня, плюс эффекты (размытие фона через Depth of Field). Лёгкая: 7 скриптов / 256 строк. **Риг любой**: код не трогает части тела. Тип анимаций должен совпадать с аватаром игры. Хаб: [[SKATER STUDIOS]].

## Файлы и условия
- Оригинал: `03 References/files/skater/Emote Wheel System.rbxl` (90 КБ). **Только приватно.**
- Кредитов и водяных знаков нет. Считаем, что действуют общие условия SKATER ❓. Безопасность: 7 скриптов проверены, опасного нет.

## Установка (README автора)
- Папку `value` (с `emoting` BoolValue) → `StarterCharacterScripts`; GUI `emote` → `StarterGui`.
- Танец/песня слота: `emote → frame → tip → slots → slotN → Configuration → danceAnim / danceSong`.
- ⚠️ **Нужен `DepthOfFieldEffect` в `Lighting`.** Без него кнопки слотов молча не работают (код вешает кнопки внутри цикла по DOF, `warn` не срабатывает). Либо добавить DOF, либо поправить `main`.

## Как устроена
`StarterGui.emote.frame`: `main` (открытие на B, привязка кнопок, DOF), `main.function`, `Spin` (кнопка), `tip.slots.slot1..4` (у каждого `Configuration` + `maineffect` + `button`).

## Чему учимся
- **Слот = папка `Configuration` с Animation и Sound** — новый танец без кода (тот же принцип «данные отдельно от логики»).
- Размытие фона (DOF) при открытии колеса — дешёвый «дорогой» эффект для любых меню.

## Ассеты
- **Танцы (4) — не играют** (автора), **исходников в файле нет** → нужны свои: `105615806404161`, `114127013482578`, `114438793622953`, `131645994841418`.
- Песни: `1845622705`, `1847417189`, `1839931391` — работают (библиотека Roblox). `125793633964645` — **не грузится** (чужое аудио) → заменить.

## Статус
Сохранена как есть. Для использования: свои 4 танца + 1 песня, DOF в Lighting.
