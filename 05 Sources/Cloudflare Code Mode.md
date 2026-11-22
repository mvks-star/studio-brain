---
type: source
tags: [source, tools, limits]
status: done
updated: 2026-11-22
---
# Cloudflare Code Mode

- Ссылка от пользователя: https://developers.cloudflare.com/agents/tools/codemode/ (страница не открылась из облака — хост закрыт сетью; разбор по [блогу Cloudflare](https://blog.cloudflare.com/code-mode-mcp/) и [launch-посту](https://blog.cloudflare.com/code-mode/) через поиск).

## Что это
MCP-инструменты превращаются в TypeScript API, модель получает 1 инструмент «написать код» (или `search()` + `execute()`), код выполняется в песочнице Cloudflare Worker. Результаты промежуточных вызовов не гоняются через контекст модели.

## Цифры
- «1M → 1k» — это **описание всех ~2500 эндпоинтов Cloudflare API**: обычный MCP ~1.17M токенов определений, Code Mode ~1 000 (−99.9% входных токенов). Не «каждая задача Claude ест 1M».

## Можем ли использовать
- Это SDK для **своих агентов на Cloudflare Workers** (Agents SDK), не переключатель в Claude Code / Pro. Переходить не нужно.
- Claude Code уже делает похожее: схемы инструментов грузятся по требованию (deferred tools), скиллы — тоже по требованию.
- **Урок для нас:** в Studio MCP есть `execute_luau` — это и есть «code mode». Агент должен делать работу **одним скриптом** (цикл, проверки, сборка окна целиком), а не десятками мелких вызовов инструментов — экономит лимит.

Связано: [[Quality Strategy]], [[Team]]
