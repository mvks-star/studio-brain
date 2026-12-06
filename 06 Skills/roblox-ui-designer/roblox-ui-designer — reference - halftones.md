---
type: source
tags: [snapshot, roblox-ui-designer]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/reference/halftones.md"
---
> Снимок `rstudio-skills/roblox-ui-designer/reference/halftones.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

# Halftones / pattern overlays (saved Nov 2026, NOT tested in a screen yet)

Source: the "Halftones" tab of the **UI Suite Lite** Studio plugin (all 20 patterns). They are white
images meant to sit on top of a coloured surface as a subtle texture (an alternative to studs:
dots, lines, waves, grids). Check them in a real screen before using them in a template.

## How to apply (same as the plugin inserts them)
```lua
local pattern = K.new("ImageLabel", {
	Name = "Pattern",
	Image = "rbxassetid://139216152517035",
	ScaleType = Enum.ScaleType.Tile,
	TileSize = UDim2.fromOffset(100, 100),     -- per pattern, table below
	ImageColor3 = Color3.new(1, 1, 1),
	ImageTransparency = 0.1,                   -- plugin preview value; on real UI start at 0.8–0.9
	Size = UDim2.fromScale(1, 1),
	ZIndex = surface.ZIndex,                   -- above the gradient, under text/icons
	Parent = surface,
})
-- copy the surface's UICorner onto the pattern so it doesn't poke out of rounded corners;
-- a UIGradient (Transparency 0 → 1) on the pattern fades it out towards the bottom.
```
Rules (same as studs): only on big coloured surfaces (headers, banners, feature tiles), one
pattern per screen, never under small text. Offset `TileSize` is in pixels — on scale-sized UI
the pattern's density changes with screen size; that's expected (studs do the same).

## The 20 patterns (plugin order)
| # | Asset | ScaleType | TileSize |
|---|---|---|---|
| 1 | rbxassetid://139216152517035 | Tile | 100 × 100 px |
| 30 | rbxassetid://109154068575222 | Tile | 1 × 1 scale (one tile = whole surface) |
| 2 | rbxassetid://114324978673912 | Tile | 100 × 100 px |
| 3 | rbxassetid://133049840661141 | Tile | 100 × 100 px |
| 4 | rbxassetid://109593953809915 | Tile | 1 × 1 scale |
| 5 | rbxassetid://95398846180027 | Tile | 1 × 1 scale |
| 6 | rbxassetid://86008660844072 | Crop | — |
| 7 | rbxassetid://110167808785392 | Tile | 1 × 1 scale |
| 8 | rbxassetid://109632673829256 | Tile | 100 × 100 px |
| 9 | rbxassetid://105610114196225 | Fit | — |
| 10 | rbxassetid://112329020709045 | Tile | 1 × 1 scale |
| 11 | rbxassetid://129028416553654 | Tile | 1 × 1 scale |
| 12 | rbxassetid://77101356008184 | Tile | 1 × 1 scale |
| 13 | rbxassetid://103104436628731 | Tile | 200 × 200 px |
| 14 | rbxassetid://74730867669792 | Tile | 1 × 1 scale |
| 15 | rbxassetid://78667950043645 | Tile | 1 × 1 scale |
| 16 | rbxassetid://78321843616484 | Tile | 1 × 1 scale |
| 17 | rbxassetid://117516762071702 | Tile | 1300 × 800 px |
| 18 | rbxassetid://83689139573526 | Tile | 1 × 1 scale |
| 19 | rbxassetid://137528136325600 | Tile | 1 × 1 scale |

"1 × 1 scale" = `TileSize = UDim2.fromScale(1, 1)`: the image is a full-surface pattern, not a
small repeating tile. Assets belong to the plugin's creator (public decals); if one stops loading,
re-insert it from the plugin.
