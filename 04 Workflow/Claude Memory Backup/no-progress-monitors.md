---
name: no-progress-monitors
description: Never stream progress events from long background jobs - each wake-up re-reads the whole huge context and burns the 5-hour limit
metadata:
  type: feedback
---

Long background jobs (Blender solver, renders, Codex): wait for ONE completion notification (Bash run_in_background), never a Monitor that emits progress lines.

**Why:** 30.11 a progress monitor woke the 800k-token session 4 times; the owner saw the 5-hour limit jump 80% → 96% while "nothing was running".

**How to apply:** one notification at the end; if the session context is large (>500k), suggest a compact before long work. Related: [[resume-pointer]].
