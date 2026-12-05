---
type: reference
tags: [reference, animation, combat, skater]
status: active
updated: 2026-12-02
---
# SKATER fist combat animations (R6 source keys)

Reference for the kit's R15 fist combat (the combat port plan was dropped by the owner on 2026-12-05). Source: SKATER STUDIOS "First-Person Fist Combat System" (`03 References/files/skater/First-Person Fist Combat System.rbxl`, `workspace.Animations` → `AnimSaves`). Copied into Ragdoll Sledding `ServerStorage.SkaterAnimations` (owner, 2.12).

What was looked at: every KeyframeSequence read through Studio MCP (keys, times, markers, easing, pose rotations). Style and numbers: skill `roblox-animation/references/skater-fight-style.md`.

- Third person: Punch1, Punch2 (0.5 s, Hit 0.27), Block (loop), Hit1, Hit2 (0.37 s), Idle (4.5 s), Run (0.63 s) — R6, baked 60 fps, Linear.
- First person (viewmodel arms, rig-independent): Punch1 (Hit 0.30), Punch2 (Hit 0.32), Idle, Run, Block — used as is.
- Author's uploaded ids (do not play for us): see [[SKATER — First-Person Fist Combat]].
