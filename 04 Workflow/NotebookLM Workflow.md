---
type: workflow
tags: [workflow, notebooklm]
status: active
updated: 2026-11-19
---
# NotebookLM Workflow

1. **Один блокнот = одна тема**, 5–15 источников (видео, статьи, отчёты). Всё в один блокнот не валить: ответы размываются.
   Темы сейчас: «AI Roblox dev workflow», «Algorithm & growth». Потом: «Monetization», «UI/UX», «Promotion (TikTok/X)» и т.д.
2. В блокноте нажать **Briefing doc / Report** (панель Studio) **или** вставить промпт ниже в чат блокнота. Gemini отдельно не нужен — NotebookLM и есть Gemini, который видит только твои источники.
3. Скопировать результат целиком → кинуть Claude.
4. Claude **сначала задаёт вопросы** (что важно, что лишнее), потом пишет заметки в `05 Sources/` и связывает с остальным.

## Приоритет авторов (блокнот «AI Roblox dev workflow», 19.11)
1. **rasdev** — главный приоритет, его слово весит больше всего.
2. **Tap** — средний.
3. **MoseyTube** — самый низкий; брать только то, что не противоречит первым двум.

## Промпт для NotebookLM (старый короткий)
```
Create a detailed briefing for a Roblox developer who builds games with AI tools (Claude Code + Roblox Studio MCP).
For every source: title, author, 5-10 key takeaways, concrete tools/settings/numbers mentioned.
Then a combined section: 1) common patterns across sources, 2) contradictions between sources,
3) concrete step-by-step workflow tips, 4) what separates quality games from low-effort AI games,
5) open questions. Use bullet points. Quote numbers exactly and say which source each came from.
```

Связано: [[YouTube Queue for NotebookLM]], [[Owner Report — AI Games on Roblox]]
