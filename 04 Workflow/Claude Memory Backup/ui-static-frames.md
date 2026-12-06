---
name: ui-static-frames
description: "Game UI frames must be pre-made in StarterGui (editable in Studio), scripts only wire them; all UI/UX lessons go into the roblox-ui-designer skill immediately"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 34c44698-b6ee-4fc2-a07b-1ded4704bbcb
  modified: 2026-11-28T15:24:52.243Z
---

UI windows are built once in edit mode and saved in StarterGui (`Visible = false`, repeatable cards as a `Template`). The client script only clones the templates, fills data and wires the buttons. Never build windows at runtime from code, even if the game's HUD does that.

Every UI/UX remark from the owner goes into the `roblox-ui-designer` skill right away (the "Частые ошибки" list or `ux-patterns`) and is pushed. The skill must grow; a fix without remembering the problem is not enough.

**Why:** owner, 28.11, very angry about inventory v1. UI designers must open and edit frames in Studio without reading code. Related problems in that build: shine sticking out of the header, unlabelled header numbers, simulator buttons in a non-simulator game.

**How to apply:** for every UI task, build static frames in StarterGui, check that decorations are clipped, match the controls to the genre, and write any lesson into the skill. Related: [[work-files-in-vault]].
