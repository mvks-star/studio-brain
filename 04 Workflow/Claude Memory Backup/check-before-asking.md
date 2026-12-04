---
name: check-before-asking
description: "Before asking the owner anything, check vault notes and past chat for an existing answer; never re-ask answered questions"
metadata:
  node_type: memory
  type: feedback
  originSessionId: a3006957-e08b-462f-88fa-3112d13fe6a5
  modified: 2026-11-25T10:52:24.513Z
---

Before putting a question to the owner, search the vault (developer notes, inbox notes, decisions) and the past transcript for an answer already given. If answered, mark the old ❓ closed in the note instead of asking again. Also don't load the owner with side chores (GitHub settings, branches) while the current focus is the vault.

**Why:** 25.11 the owner got angry: amortdm "no YouTube channel" and the cleared YouTube queue were already answered, yet still open in notes and asked again — it looked like Claude wasn't in the vault.

**How to apply:** grep the vault for the topic before every owner question; when a question is answered, update the note's ❓ right away. Related: [[explain-plainly]].
