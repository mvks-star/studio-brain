---
type: workflow
tags: [workflow, agents, gemini, antigravity]
status: active
updated: 2026-12-06
---
# Antigravity CLI (agy) — второй агент на Gemini

Проверено 6.12 на ПК владельца. Команда: [[Team]]. Почему не gemini-cli: Google 18.06.2026 отключил вход через аккаунт в Gemini CLI для AI Pro/Ultra, Plus там не поддерживался вовсе ([страница Google](https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals?hl=en)).

## Факты (6.12)
- Установлен: `%LOCALAPPDATA%\agy\bin\agy.exe`, версия 1.5.25. Вход общий с приложением Antigravity (2.36) — подписка владельца, ключ не нужен.
- `agy models`: только **Gemini 4 Hydrogen** (low / medium / high / xhigh).
- `agy usage`: «Gemini Models — Weekly Limit Remaining 100%», сброс 13.12 → **лимит недельный**.
- Режим `--mode auto` на этом Windows не работает (нужен 11 24H2 с обновлением августа 2026) — остаётся обычный режим.
- Без окна: `agy -p "задание" --print-timeout 240s` (как `codex exec`).

## Картинки
- В agy есть подагент `image-generator` с инструментом `generate_image`, но оба теста 6.12 упали: `HTTP 500: Internal error encountered`. Причина ❓ (сбой сервера или Plus без генерации). Повторить позже; пока картинки — по скиллу `roblox-image-gen` (Gemini в браузере → ChatGPT).

## Для чего нам
- Второе мнение по визуалу (скрин против референса), первый проход по видео, фоновая рутина — как [[Codex Agent]] ❓ (ещё не пробовали на реальной задаче).