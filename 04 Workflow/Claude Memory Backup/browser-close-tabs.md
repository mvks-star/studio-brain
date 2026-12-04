---
name: browser-close-tabs
description: Built-in browser — close every tab as soon as the task is done; never leave sites open that can pop passkey/sign-in prompts
metadata:
  node_type: memory
  type: feedback
  originSessionId: a3006957-e08b-462f-88fa-3112d13fe6a5
  modified: 2026-11-26T09:22:04.090Z
---

When I use the built-in browser, I close all tabs right after the task (tabs_close each one). I never leave signed-in sites (X etc.) or sites with a "Sign in" button open in the background, and I never click sign-in / passkey flows myself. If a site pops a passkey or sign-in prompt, I tell the owner to cancel it and close that tab.

**Why:** 26.11 a passkey prompt popped up for the owner while I browsed RoTerminal with the X tab still open; the owner saw it as a rules violation.

**How to apply:** last step of any browser task = close all tabs; read-only sites only; prefer get_page_text / JS reads, no clicks on auth UI. Related: [[check-before-asking]].
