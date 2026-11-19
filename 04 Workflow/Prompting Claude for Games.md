---
type: workflow
tags: [workflow]
status: active
updated: 2026-11-19
---
# Prompting Claude for Games

- **Никогда** «make me a game» ([[rasdev]]). Всегда полный план:
  1) один геймплейный цикл, 2) первая минута, 3) лестница апгрейдов, 4) цель игры.
- [[Tap]]: пиши промпт как эссе → улучши → итерации; храни системы прошлых игр в vault и проси «возьми из Obsidian то, что делали в игре X».
- Не брать первую идею Claude вслепую — проверять потенциал.
- ИИ — ассистент: дизайн-основы (первая минута, удержание) задаёт человек.

## Шаблон
```
Game: <название>, жанр, аудитория (16+ / все)
Core loop: <действие → награда → апгрейд>
First minute: 0–5 s ..., 10–20 s ..., 30 s ..., 40 s ...
Upgrade ladder: <5–10 ступеней>
Goal: <что значит «прошёл»>
V1 scope: (V1 Build Order) — без офлайн-дохода, второго мира, кодов, катсцен
Monetization model: A (non-obstructive) / B (friction) — см. Monetization Models
Build now: шаг N из V1 Build Order
```

Связано: [[V1 Build Order]], [[Monetization Models]]
