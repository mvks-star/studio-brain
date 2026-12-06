---
name: studio-plugin-detection
description: To find an open Studio plugin, read PluginGuiService children's Title, not Name; owner uses VFX Studio plugin as texture/VFX ID library
metadata:
  type: feedback
---

Most plugin windows in PluginGuiService are named just "PluginGui"; identify them by `.Title` (and CoreGui containers like `VFXStudio_*`). On 2026-11-21 I wrongly told the owner the "VFX Studio" plugin was not open because I only checked names.

**Why:** owner relies on the VFX Studio plugin (tabs All/User/Static/Flipbook, cards with ID + keywords, Insert button) as the source of texture IDs; missing it wastes their time.
**How to apply:** before saying a plugin is absent, list every PluginGui `.Title` and search CoreGui for its name. Plugin catalog data lives in the plugin's own memory: Studio MCP sees only what the panel renders (card images, the DisplayInfo panel with Name/ID/Keywords after a click, or objects after Insert). Related: [[codex-agent]].
