---
type: source
tags: [snapshot, claude-setup]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/claude-setup/ASSETS.md"
---
> Снимок `rstudio-skills/claude-setup/ASSETS.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[claude-setup]] · Репозиторий: [[rstudio-skills]]

# Shared asset ids (owner's picks, all skills)

Use these instead of searching or uploading. Owner's rule (2026-11-17): keep test builds light.

| Use | Id | Rule |
|---|---|---|
| **Placeholder icon** | `rbxassetid://121789793513013` | EVERY icon (items, currency, HUD tiles, hotbar, header icons) uses this until the owner asks for the final-polish pass. Don't hunt for "matching" icons. |
| Sunray (rays behind rewards / icons) | `rbxassetid://72235498269874` | variant 1; put one under almost every icon, ~1.8× the icon, ZIndex 1–2 below it |
| Sunray | `rbxassetid://134150243579504` | variant 2; use where the reference shows rays/glow |
| Hover shine (gloss slash) | `rbxassetid://112589768271794` | ImageLabel that sweeps left → right over a button on hover and fades (UIMotion `Effects.Shine`) |
| Studs texture | `rbxassetid://82443028083298` | the owner's stud overlay; tiny and faint |
| Halftone / pattern overlays | see `roblox-ui-designer/reference/halftones.md` | white tile images at high transparency on big coloured surfaces; pick the one that matches the style |
| Checker pattern (white) | `rbxassetid://4503678079` | from decal 4503678083 (no scripts); Tile + UIGradient Transparency top 1 → bottom 0 |

## Text outline (global)
- Default: the text gets a plain **UIStroke** (Contextual), thickness matched to the reference, never over-thick on big titles.
- A text shadow (offset dark copy or `UIShadow` Mode = Text) is **optional**, only when the reference or the owner asks.
- Surfaces (buttons, cards, windows) may have a `UIShadow` (dark, offset down) for depth when the reference shows a darker bottom edge.
