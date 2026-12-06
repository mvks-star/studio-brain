---
name: npc-marketplace-assets
description: "Claude designs NPC looks per game theme and may use official Roblox Marketplace accessories, clothing and animation packs (owner guarantees permission)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 34c44698-b6ee-4fc2-a07b-1ded4704bbcb
  modified: 2026-12-04T20:09:37.692Z
---

For NPCs, Claude decides the outfit for the game's theme: clothing, accessories, hair and animation packs. These may be taken from the official Roblox Marketplace and inserted by id in Studio. The owner guarantees that using these assets in our places is allowed.

Still never upload anything to Roblox.

**Why:** owner decision 28.11, for the NPC/enemies system planned after the animation skill.

**Checked 4.12:**
- The only official rule is the 2023 DevForum policy "Experiences using Marketplace Items", and its rollout is **paused**. It covers only items players equip: prompt a purchase, never offer off-sale items. It says nothing about NPCs.
- Animations play only when they are owned by the game owner or by Roblox, so other creators' UGC animation packs won't play; Roblox's own packs will.
- Pulling an accessory mesh out to use as a decoration is not covered by any official rule, so we don't do it.

**How to apply:** when building NPCs, pick a themed look and list the asset ids used in the game note. See the vault note `04 Workflow/Systems Roadmap.md`. Related: [[work-files-in-vault]].
