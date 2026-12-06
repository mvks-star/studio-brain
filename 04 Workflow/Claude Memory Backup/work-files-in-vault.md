---
name: work-files-in-vault
description: "All game work files (FBX, blend, build scripts, Codex tasks/reports, compare sheets) must be saved into the vault and pushed, never only on a local disk"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 34c44698-b6ee-4fc2-a07b-1ded4704bbcb
  modified: 2026-11-27T16:06:22.188Z
---

Every working file of a game goes into the vault under `03 References/files/<game>/` and is pushed after each stage. This covers models (FBX/blend/GLB), build scripts, Codex TASK/FEEDBACK/REPORT files and compare sheets. RESUME notes use paths inside the vault, not one PC's paths.

**Why:** the owner works from two PCs (`MaxSp` and `maksg`). On 27.11 the Ragdoll Sledding files existed only in `D:\Studio\Exports` on the other PC, so the session could not continue. The owner was very angry: the vault exists for exactly this.

**How to apply:** after each build, Codex run or export, copy the outputs into the vault and push. If a file is larger than 50 MB, tell the owner. Related: [[gameready-models]].
