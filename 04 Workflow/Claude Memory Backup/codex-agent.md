---
name: codex-agent
description: "Owner wants Codex CLI (bundled in Codex Desktop, ChatGPT login) used as an extra agent when available"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 34c44698-b6ee-4fc2-a07b-1ded4704bbcb
  modified: 2026-11-20T17:16:27.481Z
---

Use the official Codex CLI as an additional agent when it is available; Claude picks the model/effort.
Path: `%LOCALAPPDATA%\OpenAI\Codex\bin\<hash>\codex.exe` (no npm install; Node is absent). Run `codex exec --skip-git-repo-check -s read-only "..."` by default.

**Why:** owner asked (2026-11-20) to use their ChatGPT subscription as a second agent.
**How to apply:** delegate reviews, second opinions, image critique, side research. Never for Studio work or uploads. On 401 token errors ask the owner to run `codex login` — never sign in for them. Details in vault note `04 Workflow/Codex Agent.md` ([[vault-structure]]).
