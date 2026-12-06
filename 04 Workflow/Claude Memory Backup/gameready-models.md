---
name: gameready-models
description: "Models for Studio must be game-ready - moving parts separate with pivot, static parts merged one mesh per material, imports as one assembled Model"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 34c44698-b6ee-4fc2-a07b-1ded4704bbcb
  modified: 2026-11-22T10:05:27.178Z
---

Every model made for Roblox Studio must be game-ready before export:
- Moving parts (sails, wheels, doors, propellers) are a separate group with the origin on the rotation axis.
- Everything static is merged into one mesh per material/color, so recoloring "wood" in Studio recolors all the wood.
- All parts stay in place, so the FBX imports as one assembled Model, with nothing to assemble by hand.

Keep the source parts in a separate collection, and export from a `<Name>GameReady` collection.

**Why:** owner's rule 2026-11-22 (windmill).

**How to apply:** for every Blender model. See the vault note "Low-poly Model Pipeline". Related: [[use-good-foundations]].
